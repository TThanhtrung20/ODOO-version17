#!/usr/bin/env python3
"""Integration checks for Smart Inventory purchase / equipment workflow.

Run inside Odoo container:
  odoo shell -d odoo_tutorial --no-http < scripts/test_smart_workflow.py
"""
import sys
import traceback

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


def ensure_groups(env):
    g_director = env.ref("smart_procurement.group_smart_director")
    g_dept = env.ref("smart_procurement.group_smart_dept_manager")
    g_purch = env.ref("smart_procurement.group_smart_purchaser")
    admin = env.ref("base.user_admin")
    admin.write({"groups_id": [(4, g.id) for g in (g_director, g_dept, g_purch)]})
    ok("Admin assigned Smart procurement groups")


def get_test_product(env):
    product = env["product.product"].search([("purchase_ok", "=", True)], limit=1)
    if not product:
        product = env["product.product"].create(
            {
                "name": "Smart Test Consumable",
                "type": "consu",
                "is_storable": True,
                "purchase_ok": True,
                "default_code": "SMART-TEST-001",
            }
        )
        ok(f"Created test product {product.default_code}")
    else:
        ok(f"Using product {product.display_name}")
    return product


def get_vendor(env):
    vendor = env["res.partner"].search([("supplier_rank", ">", 0)], limit=1)
    if not vendor:
        vendor = env["res.partner"].create({"name": "Smart Test Vendor", "supplier_rank": 1})
        ok("Created test vendor")
    else:
        ok(f"Using vendor {vendor.name}")
    return vendor


def test_material_workflow(env, product, vendor):
    Request = env["smart.purchase.request"]
    req = Request.create(
        {
            "request_type": "material",
            "vendor_id": vendor.id,
            "line_ids": [
                (0, 0, {"product_id": product.id, "quantity": 2, "estimated_price": 10.0})
            ],
        }
    )
    try:
        req.action_submit()
        req.action_dept_approve()
        try:
            req.action_approve()
            if req.state == "approved":
                ok("Material: dept → purchasing approve")
            else:
                fail(f"Material approve state={req.state}")
        except Exception as e:
            fail("Material purchasing approve", e)

        req.action_create_purchase_order()
        if req.purchase_order_id and req.state == "po_created":
            ok("Material: PO created")
        else:
            fail("Material PO not created")
    except Exception as e:
        fail("Material workflow", e)
    finally:
        if req.purchase_order_id:
            req.purchase_order_id.button_cancel()
        req.unlink()


def test_equipment_director_gate(env, product, vendor):
    Request = env["smart.purchase.request"]
    req = Request.create(
        {
            "request_type": "equipment",
            "vendor_id": vendor.id,
            "line_ids": [
                (0, 0, {"product_id": product.id, "quantity": 1, "estimated_price": 100.0})
            ],
        }
    )
    try:
        req.action_submit()
        req.action_dept_approve()
        blocked = False
        try:
            req.action_approve()
        except Exception:
            blocked = True
        if blocked and req.state == "dept_approved":
            ok("Equipment: purchasing blocked before director")
        else:
            fail(f"Equipment should block purchasing before director (state={req.state})")

        req.action_director_approve()
        req.action_approve()
        if req.state == "approved":
            ok("Equipment: director → purchasing approve")
        else:
            fail(f"Equipment approve state={req.state}")

        req.action_create_purchase_order()
        po = req.purchase_order_id
        if not po:
            fail("Equipment PO missing")
            return

        po.button_confirm()
        picking = po.picking_ids.filtered(lambda p: p.picking_type_code == "incoming")[:1]
        if not picking:
            fail("Equipment: no incoming picking")
            return
        ok("Equipment: incoming picking created")

        for move in picking.move_ids:
            move.quantity = move.product_uom_qty
        picking.button_validate()
        if req.state == "done" and req.equipment_count >= 1:
            ok(f"Equipment: receipt done, {req.equipment_count} asset(s), request done")
        else:
            fail(f"Equipment after receipt state={req.state} count={req.equipment_count}")
    except Exception as e:
        fail("Equipment workflow", e)
    finally:
        if req.equipment_ids:
            req.equipment_ids.unlink()
        req.write({"purchase_order_id": False, "picking_id": False})
        req.unlink()


def test_modules_installed(env):
    modules = [
        "smart_inventory",
        "smart_procurement",
        "smart_purchase_request",
        "smart_manufacturing",
        "purchase",
        "stock",
        "mrp",
        "maintenance",
    ]
    Mod = env["ir.module.module"]
    for name in modules:
        mod = Mod.search([("name", "=", name)], limit=1)
        if mod.state == "installed":
            ok(f"Module {name} installed")
        else:
            fail(f"Module {name} state={mod.state}")


print("=== Smart workflow integration tests ===\n")
print("-- Module check --")
test_modules_installed(env)
print("\n-- Setup --")
ensure_groups(env)
product = get_test_product(env)
vendor = get_vendor(env)
print("\n-- Material workflow --")
test_material_workflow(env, product, vendor)
print("\n-- Equipment + director + auto asset --")
test_equipment_director_gate(env, product, vendor)

print(f"\n=== Summary: {len(passed)} passed, {len(errors)} failed ===")
for e in errors:
    print(f"  - {e}")
sys.exit(1 if errors else 0)
