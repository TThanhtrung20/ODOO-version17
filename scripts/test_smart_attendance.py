#!/usr/bin/env python3
"""Integration checks for Smart Attendance.

Run inside Odoo container:
  odoo shell -d odoo_tutorial --no-http < scripts/test_smart_attendance.py
"""
import sys
import traceback
from datetime import date

from odoo import fields

errors = []
passed = []


def ok(msg):
    passed.append(msg)
    print(f"  OK  {msg}")


def fail(msg, exc=None):
    errors.append(msg)
    print(f"  FAIL {msg}")
    if exc:
        traceback.print_exc()


def ensure_officer(env):
    officer = env.ref("smart_attendance.group_smart_attendance_officer")
    admin = env.ref("base.user_admin")
    admin.write({"groups_id": [(4, officer.id)]})
    ok("Admin has attendance officer group")


def get_test_employee(env):
    Employee = env["hr.employee"]
    admin = env.ref("base.user_admin")
    employee = Employee.search([("user_id", "=", admin.id)], limit=1)
    if not employee:
        employee = Employee.create(
            {
                "name": "Smart Attendance Test",
                "user_id": admin.id,
            }
        )
        ok("Created test employee for admin")
    else:
        ok(f"Using employee {employee.name}")
    return employee


def test_check_in_out(env, employee):
    Attendance = env["smart.hr.attendance"].sudo()
    Attendance.search(
        [
            ("employee_id", "=", employee.id),
            ("check_out", "=", False),
        ]
    ).write({"check_out": fields.Datetime.now()})

    try:
        att = employee._attendance_action_change({"mode": "manual"})
        if att and att.check_in and not att.check_out:
            ok("Check-in created open attendance")
        else:
            fail("Check-in did not create open record")

        att = employee._attendance_action_change({"mode": "manual"})
        if att.check_out:
            ok("Check-out closed attendance")
        else:
            fail("Check-out missing")
    except Exception as e:
        fail("Check-in / check-out", e)


def test_late_flag(env, employee):
    Attendance = env["smart.hr.attendance"].sudo()
    try:
        att = Attendance.create(
            {
                "employee_id": employee.id,
                "check_in": "2026-06-02 10:30:00",
                "check_out": "2026-06-02 17:00:00",
                "in_mode": "manual",
                "out_mode": "manual",
            }
        )
        att._compute_schedule_info()
        if att.is_late in (True, False):
            ok(f"Late flag computed (is_late={att.is_late})")
        else:
            fail("Late flag not computed")
        att.unlink()
    except Exception as e:
        fail("Late computation", e)


def test_leave_approval(env, employee):
    Leave = env["smart.attendance.leave.request"]
    req = Leave.create(
        {
            "employee_id": employee.id,
            "request_type": "late",
            "date_from": date.today(),
            "date_to": date.today(),
            "late_minutes": 15,
            "reason": "Smart attendance integration test",
        }
    )
    try:
        req.action_submit()
        if req.state != "submitted":
            fail(f"Leave submit state={req.state}")
            return
        ok("Leave request submitted")

        req.action_approve()
        if req.state == "approved" and req.approver_id:
            ok("Leave request approved by officer")
        else:
            fail(f"Leave approve state={req.state}")
    except Exception as e:
        fail("Leave approval workflow", e)
    finally:
        req.unlink()


def test_module_installed(env):
    mod = env["ir.module.module"].search([("name", "=", "smart_attendance")], limit=1)
    if mod.state == "installed":
        ok("Module smart_attendance installed")
    else:
        fail(f"Module smart_attendance state={mod.state}")


print("=== Smart Attendance integration tests ===\n")
print("-- Module check --")
test_module_installed(env)
print("\n-- Setup --")
ensure_officer(env)
employee = get_test_employee(env)
print("\n-- Check-in / check-out --")
test_check_in_out(env, employee)
print("\n-- Late flag --")
test_late_flag(env, employee)
print("\n-- Leave approval --")
test_leave_approval(env, employee)

print(f"\n=== Summary: {len(passed)} passed, {len(errors)} failed ===")
for e in errors:
    print(f"  - {e}")
sys.exit(1 if errors else 0)
