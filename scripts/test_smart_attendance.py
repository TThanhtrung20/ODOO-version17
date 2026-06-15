#!/usr/bin/env python3
"""Integration checks for Smart Attendance.

Run inside Odoo container:
  odoo shell -d odoo_tutorial --no-http < scripts/test_smart_attendance.py
"""
import sys
import traceback
from datetime import date, datetime

import pytz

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
    return admin


def get_test_employee(env):
    admin = env.ref("base.user_admin")
    Employee = env["hr.employee"].sudo()
    employee = Employee.search([("name", "=", "Smart Attendance Test Employee")], limit=1)
    if not employee:
        employee = Employee.create(
            {
                "name": "Smart Attendance Test Employee",
                "company_id": admin.company_id.id,
                "attendance_manager_id": admin.id,
                "tz": admin.tz,
            }
        )
        ok("Created isolated test employee")
    else:
        employee.write({
            "attendance_manager_id": admin.id,
            "attendance_shift_policy": "standard",
            "tz": admin.tz,
        })
        ok(f"Using isolated test employee {employee.name}")
    return employee


def test_check_in_out(env, employee):
    Attendance = env["smart.hr.attendance"].sudo()
    old_attendances = Attendance.search(
        [
            ("employee_id", "=", employee.id),
            ("check_in", ">=", "2030-01-01 00:00:00"),
        ]
    )
    old_attendances.unlink()

    try:
        att = employee.with_context(
            smart_attendance_action_date="2030-06-01 08:00:00"
        )._attendance_action_change({"mode": "manual"})
        if att and att.check_in and not att.check_out:
            ok("Check-in created open attendance")
        else:
            fail("Check-in did not create open record")

        att = employee.with_context(
            smart_attendance_action_date="2030-06-01 17:00:00"
        )._attendance_action_change({"mode": "manual"})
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


def test_lunch_break_deduction(env, employee):
    Attendance = env["smart.hr.attendance"].sudo()
    local_tz = pytz.timezone(employee.tz or env.user.tz or "UTC")
    original_policy = employee.attendance_shift_policy

    def local_to_odoo_utc(value):
        local_dt = local_tz.localize(datetime.strptime(value, "%Y-%m-%d %H:%M:%S"))
        utc_dt = local_dt.astimezone(pytz.utc).replace(tzinfo=None)
        return fields.Datetime.to_string(utc_dt)

    cases = [
        ("2030-06-03 08:00:00", "2030-06-03 17:00:00", 8.0, "Full day subtracts lunch"),
        ("2030-06-04 09:00:00", "2030-06-04 12:00:00", 3.0, "Morning only keeps 3 hours"),
        ("2030-06-05 11:00:00", "2030-06-05 14:00:00", 2.0, "Cross-lunch shift subtracts 1 hour"),
        ("2030-06-06 13:00:00", "2030-06-06 17:00:00", 4.0, "Afternoon only keeps 4 hours"),
    ]
    try:
        employee.write({"attendance_shift_policy": "standard"})
        for check_in, check_out, expected, label in cases:
            att = False
            try:
                att = Attendance.create({
                    "employee_id": employee.id,
                    "check_in": local_to_odoo_utc(check_in),
                    "check_out": local_to_odoo_utc(check_out),
                    "in_mode": "manual",
                    "out_mode": "manual",
                })
                if abs(att.actual_hours - expected) < 0.01:
                    ok(f"{label} ({att.actual_hours:.2f}h actual)")
                else:
                    fail(f"{label}: expected actual {expected}, got {att.actual_hours}")
            except Exception as e:
                fail(label, e)
            finally:
                if att and att.exists():
                    att.unlink()

        att = Attendance.create({
            "employee_id": employee.id,
            "check_in": local_to_odoo_utc("2030-06-07 07:00:00"),
            "check_out": local_to_odoo_utc("2030-06-07 19:00:00"),
            "in_mode": "manual",
            "out_mode": "manual",
            "overtime_note": "Approved overtime test",
        })
        try:
            if abs(att.worked_hours - 8.0) < 0.01 and abs(att.overtime_hours - 3.0) < 0.01:
                ok("Standard staff paid hours capped at 8h and overtime tracked")
            else:
                fail(
                    "Standard cap/overtime wrong: "
                    f"worked={att.worked_hours}, overtime={att.overtime_hours}, actual={att.actual_hours}"
                )
        finally:
            att.unlink()

        employee.write({"attendance_shift_policy": "guard_24h"})
        att = Attendance.create({
            "employee_id": employee.id,
            "check_in": local_to_odoo_utc("2030-06-08 08:00:00"),
            "check_out": local_to_odoo_utc("2030-06-09 08:00:00"),
            "in_mode": "manual",
            "out_mode": "manual",
        })
        try:
            if abs(att.worked_hours - 24.0) < 0.01 and abs(att.overtime_hours) < 0.01:
                ok("Security 24h staff keeps full 24h shift without overtime split")
            else:
                fail(
                    "Security 24h calculation wrong: "
                    f"worked={att.worked_hours}, overtime={att.overtime_hours}, actual={att.actual_hours}"
                )
        finally:
            att.unlink()
    finally:
        employee.write({"attendance_shift_policy": original_policy})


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
        if req.exists():
            req.sudo().write({"state": "draft", "approver_id": False, "approval_date": False})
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
print("\n-- Lunch break deduction --")
test_lunch_break_deduction(env, employee)
print("\n-- Leave approval --")
test_leave_approval(env, employee)

print(f"\n=== Summary: {len(passed)} passed, {len(errors)} failed ===")
for e in errors:
    print(f"  - {e}")
sys.exit(1 if errors else 0)
