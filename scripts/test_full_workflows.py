#!/usr/bin/env python3
"""End-to-end checks for the main Smart ERP workflows.

Run inside Odoo container:
  odoo shell -d odoo_tutorial --no-http < scripts/test_full_workflows.py
"""
import os
import sys
import traceback
from datetime import datetime

from odoo import fields


errors = []
passed = []
cleanup = []
suffix = datetime.utcnow().strftime("%Y%m%d%H%M%S%f")
tag = f"CODEX-FULL-{suffix}"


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


def track(record):
    cleanup.append(record)
    return record


def get_warehouse(env):
    warehouse = env["stock.warehouse"].search([("company_id", "=", env.company.id)], limit=1)
    if not warehouse:
        warehouse = env["stock.warehouse"].search([], limit=1)
    if not warehouse:
        raise RuntimeError("No stock warehouse found")
    ok(f"Using warehouse {warehouse.display_name}")
    return warehouse


def get_vendor(env):
    vendor = env["res.partner"].create(
        {"name": f"{tag} Vendor", "supplier_rank": 1, "company_type": "company"}
    )
    return track(vendor)


def make_component(env, warehouse, name, code, unit_tracking=False, qty=0.0):
    category = track(env["smart.component.category"].create({"name": f"{tag} Category"}))
    component = env["smart.component"].create(
        {
            "name": name,
            "code": code,
            "category_id": category.id,
            "warehouse_id": warehouse.id,
            "use_unit_tracking": unit_tracking,
            "qty_on_hand": qty,
            "qty_per_package": 1,
            "uom": "pcs",
            "standard_price": 12.5,
        }
    )
    return track(component)


def make_product(env, warehouse, name, code):
    Product = env["product.product"]
    vals = {
        "name": name,
        "default_code": code,
        "purchase_ok": True,
        "sale_ok": False,
        "standard_price": 100.0,
    }
    if "is_storable" in Product._fields:
        vals.update({"type": "consu", "is_storable": True})
    else:
        vals["type"] = "product"
    if "smart_warehouse_id" in Product._fields:
        vals["smart_warehouse_id"] = warehouse.id
    if "company_id" in Product._fields and warehouse.company_id:
        vals["company_id"] = warehouse.company_id.id
    product = Product.create(vals)
    return track(product)


def test_smart_inbound_receipt(env, warehouse, vendor, component):
    receipt = track(
        env["smart.inbound.receipt"].create(
            {
                "partner_id": vendor.id,
                "warehouse_id": warehouse.id,
                "origin": tag,
                "component_line_ids": [
                    (0, 0, {"component_id": component.id, "quantity": 10.0})
                ],
            }
        )
    )
    receipt.action_confirm()
    component.invalidate_recordset(["qty_on_hand", "qty_on_hand_stock", "qty_available"])
    require(receipt.state == "done", "Smart inbound receipt confirmed")
    require(abs(component.qty_on_hand - 10.0) < 0.0001, "Inbound receipt increased component stock")
    return receipt


def test_component_issue(env, warehouse, component):
    issue = track(
        env["smart.component.issue"].create(
            {
                "issue_type": "internal",
                "warehouse_id": warehouse.id,
                "origin": tag,
                "line_ids": [
                    (
                        0,
                        0,
                        {
                            "component_id": component.id,
                            "quantity": 3.0,
                            "is_checked": True,
                        },
                    )
                ],
            }
        )
    )
    issue.action_confirm()
    component.invalidate_recordset(["qty_on_hand", "qty_on_hand_stock", "qty_available"])
    require(issue.state == "done", "Component issue confirmed")
    require(abs(component.qty_on_hand - 7.0) < 0.0001, "Component issue deducted stock")
    require(bool(issue.usage_ids), "Component usage history created")
    return issue


def test_barcode_scan(env, warehouse, component):
    receipt = track(
        env["smart.inbound.receipt"].create(
            {
                "warehouse_id": warehouse.id,
                "origin": f"{tag}-BARCODE",
            }
        )
    )
    wizard = env["smart.component.barcode.wizard"].create(
        {"inbound_receipt_id": receipt.id, "barcode": component.code}
    )
    wizard.action_scan()
    line = receipt.component_line_ids.filtered(lambda item: item.component_id == component)[:1]
    require(line and abs(line.quantity - 1.0) < 0.0001, "Barcode scan added component quantity")
    return receipt


def test_manufacturing_order(env, warehouse, component):
    product = make_product(env, warehouse, f"{tag} Finished Product", f"{tag}-FIN")
    component_line = track(
        env["smart.product.component.line"].create(
            {
                "product_tmpl_id": product.product_tmpl_id.id,
                "product_id": product.id,
                "component_id": component.id,
                "quantity": 2.0,
            }
        )
    )
    picking_type = env["stock.picking.type"].search(
        [("code", "=", "mrp_operation"), ("company_id", "in", [False, env.company.id])],
        limit=1,
    )
    if not picking_type:
        fail("Manufacturing picking type not found")
        return None
    mo = track(
        env["mrp.production"].create(
            {
                "product_id": product.id,
                "product_qty": 2.0,
                "product_uom_id": product.uom_id.id,
                "picking_type_id": picking_type.id,
                "company_id": env.company.id,
            }
        )
    )
    issue = track(
        env["smart.component.issue"].create(
            {
                "production_id": mo.id,
                "issue_type": "production",
                "warehouse_id": warehouse.id,
                "origin": mo.name,
            }
        )
    )
    issue.action_load_from_mo()
    require(bool(issue.line_ids), "Production pick list loaded components from MO")
    loaded = issue.line_ids.filtered(lambda item: item.component_id == component)[:1]
    require(
        loaded and abs(loaded.quantity - component_line.quantity * mo.product_qty) < 0.0001,
        "Production pick list quantity matches product component setup",
    )
    issue.line_ids.write({"is_checked": True})
    issue.action_confirm()
    require(issue.state == "done", "Production component issue confirmed")
    try:
        mo.action_confirm()
        ok("Manufacturing order confirmed")
    except Exception as exc:
        fail("Manufacturing order confirm", exc)
    return mo


def test_nvlsx_import(env):
    try:
        import openpyxl
    except ImportError as exc:
        fail("NVLSX Excel import dependency openpyxl is missing", exc)
        return

    path = f"/tmp/{tag}-nvlsx.xlsx"
    sheet_name = "NVLSX TH\u00c1NG 06"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet_name
    ws.append(["", "", "", "", "", "", "", ""])
    ws.append(["Name", "UoM", "Qty", "Unit Price", "Total", "Vendor", "Category", "Date"])
    ws.append([f"{tag} Imported Product", "pcs", 1, 50.0, 50.0, "", "Test", datetime(2026, 6, 1)])
    wb.save(path)
    wb.close()

    stats = env["smart.nvlsx.importer"].import_file(path=path, sheets=[sheet_name], skip_existing=False)
    require(stats["created"] == 1 and stats["errors"] == 0, "NVLSX Excel import created one request")
    request = env["smart.purchase.request"].search(
        [("nvlsx_import_key", "=", f"NVLSX|{sheet_name}|3")],
        limit=1,
    )
    require(bool(request), "Imported purchase request can be found by import key")
    if request:
        track(request)
    try:
        os.remove(path)
    except OSError:
        pass


def cleanup_records(env):
    for record in reversed(cleanup):
        try:
            with env.cr.savepoint():
                record = record.exists()
                if not record:
                    continue
                if record._name == "smart.component.issue" and record.state in ("done", "partial"):
                    record.sudo().write({"reverse_reason": "Test cleanup"})
                    record.sudo().action_reverse()
                elif record._name == "smart.inbound.receipt":
                    component_receipts = record.component_receipt_ids
                    if record.state == "done":
                        record.sudo().write({"reverse_reason": "Test cleanup"})
                        record.sudo().action_reverse()
                    component_receipts.exists().sudo().unlink()
                elif record._name == "smart.component":
                    env["smart.component.receipt"].search(
                        [("component_id", "=", record.id), ("origin", "ilike", tag)]
                    ).sudo().unlink()
                elif record._name == "mrp.production" and record.state not in ("cancel", "done"):
                    try:
                        record.sudo().action_cancel()
                    except Exception:
                        pass
                elif record._name == "smart.purchase.request":
                    record.sudo().write(
                        {
                            "state": "draft",
                            "purchase_order_id": False,
                            "picking_id": False,
                        }
                    )
                elif record._name == "product.product":
                    record.sudo().write({"active": False})
                    continue
                if record.exists():
                    record.sudo().unlink()
        except Exception as exc:
            print(f"  WARN cleanup failed for {record._name}({record.ids}): {exc}")
    try:
        env.cr.commit()
    except Exception:
        pass


print("=== Full Smart ERP workflow tests ===\n")
try:
    print("-- Setup --")
    warehouse = get_warehouse(env)
    vendor = get_vendor(env)
    component = make_component(
        env,
        warehouse,
        f"{tag} Bulk Component",
        f"{tag}-BULK",
        unit_tracking=False,
        qty=0.0,
    )

    print("\n-- Smart inbound receipt --")
    test_smart_inbound_receipt(env, warehouse, vendor, component)

    print("\n-- Component issue --")
    test_component_issue(env, warehouse, component)

    print("\n-- Barcode scan --")
    test_barcode_scan(env, warehouse, component)

    print("\n-- Manufacturing order + production pick list --")
    test_manufacturing_order(env, warehouse, component)

    print("\n-- NVLSX Excel import --")
    test_nvlsx_import(env)
finally:
    print("\n-- Cleanup --")
    cleanup_records(env)

print(f"\n=== Summary: {len(passed)} passed, {len(errors)} failed ===")
for error in errors:
    print(f"  - {error}")
sys.exit(1 if errors else 0)
