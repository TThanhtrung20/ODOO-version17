#!/usr/bin/env python3
"""Usability checks for Smart Attendance leave requests.

Run inside Odoo container:
  odoo shell -d odoo_tutorial --no-http < scripts/test_smart_attendance_leave_usability.py
"""
import sys
import traceback

from odoo import fields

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


print("=== Smart Attendance leave usability tests ===\n")

try:
    admin = env.ref("base.user_admin")
    employee = env["hr.employee"].search([("user_id", "=", admin.id)], limit=1)
    if not employee:
        employee = env["hr.employee"].create({
            "name": "Smart Attendance Leave UX",
            "user_id": admin.id,
        })
    ok("Test employee is linked to admin")

    Leave = env["smart.attendance.leave.request"].with_user(admin)
    defaults = Leave.default_get(["employee_id", "date_from", "date_to", "request_type"])
    if defaults.get("employee_id") == employee.id:
        ok("Leave request defaults to current user's employee")
    else:
        fail(f"Leave request employee default is wrong: {defaults.get('employee_id')}")
    today = fields.Date.context_today(Leave)
    if defaults.get("date_from") == today and defaults.get("date_to") == today:
        ok("Leave request defaults to today")
    else:
        fail(f"Leave request date defaults are wrong: {defaults}")

    action = env.ref("smart_attendance.action_smart_attendance_leave_request_my")
    context = action.context or "{}"
    if "default_employee_id" not in context:
        ok("My leave requests action does not override employee default")
    else:
        fail("My leave requests action still overrides employee default")
except Exception as exc:
    fail("Leave usability checks crashed", exc)

print(f"\n=== Summary: {len(passed)} passed, {len(errors)} failed ===")
for error in errors:
    print(f"  - {error}")
sys.exit(1 if errors else 0)
