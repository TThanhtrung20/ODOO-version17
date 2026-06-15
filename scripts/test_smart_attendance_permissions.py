#!/usr/bin/env python3
"""Permission checks for Smart Attendance user/admin split.

Run inside Odoo container:
  odoo shell -d odoo_tutorial --no-http < scripts/test_smart_attendance_permissions.py
"""
import sys
import traceback

from odoo import fields
from odoo.exceptions import AccessError, UserError

errors = []
passed = []


def ok(message):
    passed.append(message)
    print(f"  OK  {message}")


def fail(message, exc=None):
    errors.append(message)
    print(f"  FAIL {message}")
    if exc:
        traceback.print_exc()


def require(condition, message):
    if condition:
        ok(message)
    else:
        fail(message)


def get_or_create_employee_user(env):
    User = env["res.users"].sudo().with_context(no_reset_password=True)
    group_user = env.ref("base.group_user")
    officer = env.ref("smart_attendance.group_smart_attendance_officer")
    manager = env.ref("smart_attendance.group_smart_attendance_manager")
    user = User.search([("login", "=", "attendance.employee@example.com")], limit=1)
    if not user:
        user = User.create({
            "name": "Attendance Employee",
            "login": "attendance.employee@example.com",
            "email": "attendance.employee@example.com",
            "groups_id": [(6, 0, [group_user.id])],
        })
    else:
        user.write({
            "groups_id": [
                (4, group_user.id),
                (3, officer.id),
                (3, manager.id),
            ]
        })

    employee = env["hr.employee"].sudo().search([("user_id", "=", user.id)], limit=1)
    if not employee:
        employee = env["hr.employee"].sudo().create({
            "name": "Attendance Employee",
            "user_id": user.id,
            "company_id": user.company_id.id,
        })
    return user, employee


def visible_menu_xmlids(env, user):
    menus = env["ir.ui.menu"].with_user(user).search([("id", "in", list(env["ir.ui.menu"].with_user(user)._visible_menu_ids()))])
    data = env["ir.model.data"].sudo().search([
        ("model", "=", "ir.ui.menu"),
        ("res_id", "in", menus.ids),
        ("module", "=", "smart_attendance"),
    ])
    return {f"{item.module}.{item.name}" for item in data}


print("=== Smart Attendance permission tests ===\n")

try:
    user, employee = get_or_create_employee_user(env)
    ok("Created normal employee user")

    visible = visible_menu_xmlids(env, user)
    expected_visible = {
        "smart_attendance.menu_smart_attendance_root",
        "smart_attendance.menu_smart_attendance_my",
        "smart_attendance.menu_smart_attendance_leave_my",
    }
    hidden_for_employee = {
        "smart_attendance.menu_smart_attendance_overview",
        "smart_attendance.menu_smart_attendance_export_this_month",
        "smart_attendance.menu_smart_attendance_reporting",
        "smart_attendance.menu_smart_attendance_export",
        "smart_attendance.menu_smart_attendance_leave_requests",
        "smart_attendance.menu_smart_attendance_configuration",
    }
    require(expected_visible <= visible, "Normal employee sees personal attendance menus")
    require(not (hidden_for_employee & visible), "Normal employee does not see admin/HR menus")

    Attendance = env["smart.hr.attendance"].sudo()
    attendance = Attendance.create({
        "employee_id": employee.id,
        "check_in": fields.Datetime.now(),
        "check_out": fields.Datetime.now(),
        "in_mode": "manual",
        "out_mode": "manual",
    })

    own_attendances = env["smart.hr.attendance"].with_user(user).search([("id", "=", attendance.id)])
    require(bool(own_attendances), "Normal employee can read own attendance")
    try:
        own_attendances.write({"check_out": fields.Datetime.now()})
        fail("Normal employee should not edit own attendance")
    except AccessError:
        ok("Normal employee cannot edit own attendance")

    admin = env.ref("base.user_admin")
    founder_group = env.ref("smart_attendance.group_smart_attendance_founder")
    admin_employee = env["hr.employee"].sudo().search([("user_id", "=", admin.id)], limit=1)
    if admin_employee:
        admin.sudo().write({"groups_id": [(3, founder_group.id)]})
        admin_attendance = Attendance.create({
            "employee_id": admin_employee.id,
            "check_in": "2026-06-01 08:00:00",
            "check_out": "2026-06-01 17:00:00",
            "in_mode": "manual",
            "out_mode": "manual",
        })
        try:
            env["smart.hr.attendance"].with_user(admin).browse(admin_attendance.id).write({
                "check_in": "2026-06-01 08:15:00",
            })
            fail("Admin should not edit own attendance when Founder/ON is off")
        except AccessError:
            ok("Admin cannot edit own attendance when Founder/ON is off")

        admin.sudo().write({"groups_id": [(4, founder_group.id)]})
        env["smart.hr.attendance"].with_user(admin).browse(admin_attendance.id).write({
            "check_in": "2026-06-01 08:30:00",
        })
        ok("Admin can edit attendance when Founder/ON is on")

        wizard_action = env["smart.hr.attendance"].with_user(admin).browse(
            admin_attendance.id
        ).action_open_edit_times_wizard()
        wizard = env[wizard_action["res_model"]].with_user(admin).browse(wizard_action["res_id"])
        wizard.write({"check_in": "2026-06-01 08:45:00"})
        wizard.action_apply()
        ok("Founder/ON user can edit attendance through Edit times wizard")
        admin_attendance.unlink()
    else:
        fail("Admin employee not found for Founder/ON attendance edit check")

    Leave = env["smart.attendance.leave.request"].with_user(user)
    leave = Leave.create({
        "employee_id": employee.id,
        "request_type": "paid_leave",
        "date_from": fields.Date.context_today(Leave),
        "date_to": fields.Date.context_today(Leave),
        "reason": "Permission test",
    })
    require(bool(leave), "Normal employee can create own leave request")
    leave.action_submit()
    require(leave.state == "submitted", "Normal employee can submit own leave request")
    try:
        leave.action_approve()
        fail("Normal employee should not approve leave requests")
    except UserError:
        ok("Normal employee cannot approve leave requests")

    try:
        env["smart.attendance.export.wizard"].with_user(user).create({}).action_export_xlsx()
        fail("Normal employee should not export company attendance")
    except AccessError:
        ok("Normal employee cannot export company attendance")

    leave.sudo().write({"state": "draft"})
    leave.sudo().unlink()
    attendance.unlink()
except Exception as exc:
    fail("Permission checks crashed", exc)

print(f"\n=== Summary: {len(passed)} passed, {len(errors)} failed ===")
for error in errors:
    print(f"  - {error}")
sys.exit(1 if errors else 0)
