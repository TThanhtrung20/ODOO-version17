#!/usr/bin/env python3
"""Check Smart Attendance monthly XLSX export.

Run inside Odoo container:
  odoo shell -d odoo_tutorial --no-http < scripts/test_smart_attendance_export.py
"""
import base64
import io
import sys
import traceback
import unicodedata

import openpyxl


errors = []


def fail(message, exc=None):
    errors.append(message)
    print(f"  FAIL {message}")
    if exc:
        traceback.print_exc()


def ok(message):
    print(f"  OK  {message}")


def plain_text(value):
    normalized = unicodedata.normalize("NFD", value or "")
    return "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn").upper()


print("=== Smart Attendance export test ===\n")

try:
    server_action = env.ref("smart_attendance.action_smart_attendance_export_this_month")
    result = server_action.run()
    if result.get("type") == "ir.actions.act_url" and "download=true" in result.get("url", ""):
        ok("One-click Export this month action returns a download")
    else:
        fail("One-click Export this month action did not return a download")

    wizard = env["smart.attendance.export.wizard"].create({
        "date_from": "2026-06-01",
        "date_to": "2026-06-30",
        "company_id": env.company.id,
    })
    action = wizard.action_export_xlsx()
    if action.get("type") == "ir.actions.act_url" and wizard.report_file:
        ok("Wizard generated downloadable XLSX action")
    else:
        fail("Wizard did not generate a download action")

    content = base64.b64decode(wizard.report_file)
    workbook = openpyxl.load_workbook(io.BytesIO(content), data_only=False)
    sheet = workbook.active
    title = plain_text(sheet["A1"].value)
    if "BANG CHAM CONG" in title:
        ok("Workbook title matches attendance template")
    else:
        fail(f"Unexpected title: {sheet['A1'].value!r}")
    if sheet.max_column >= 40 and sheet.max_row >= 5:
        ok(f"Workbook dimensions look valid ({sheet.max_row} rows x {sheet.max_column} cols)")
    else:
        fail(f"Workbook dimensions too small ({sheet.max_row} rows x {sheet.max_column} cols)")
except Exception as exc:
    fail("Export wizard crashed", exc)

print(f"\n=== Summary: {0 if errors else 4} passed, {len(errors)} failed ===")
sys.exit(1 if errors else 0)
