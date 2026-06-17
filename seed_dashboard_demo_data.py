#!/usr/bin/env python3
"""Seed demo products with stock-threshold values for the Smart Inventory dashboard."""
import xmlrpc.client

ODOO_URL = "http://localhost:8069"
ODOO_DB = "odoo_tutorial"
ODOO_USERNAME = "admin@example.com"
ODOO_PASSWORD = "admin123"


def connect():
    common = xmlrpc.client.ServerProxy(f"{ODOO_URL}/xmlrpc/2/common")
    uid = common.authenticate(ODOO_DB, ODOO_USERNAME, ODOO_PASSWORD, {})
    if not uid:
        raise RuntimeError("Authentication failed")
    models = xmlrpc.client.ServerProxy(f"{ODOO_URL}/xmlrpc/2/object")
    return uid, models


def main():
    uid, models = connect()
    product_ids = models.execute_kw(
        ODOO_DB,
        uid,
        ODOO_PASSWORD,
        "product.product",
        "search",
        [[]],
        {"limit": 20},
    )

    updated = 0
    for idx, product_id in enumerate(product_ids, start=1):
        vals = {
            "smart_min_qty": 5 if idx % 2 else 2,
            "smart_max_qty": 20 if idx % 2 else 10,
            "smart_is_critical": idx in (1, 3, 5),
            "smart_note": "Demo dashboard threshold",
        }
        models.execute_kw(
            ODOO_DB,
            uid,
            ODOO_PASSWORD,
            "product.product",
            "write",
            [[product_id], vals],
        )
        updated += 1

    print(f"Updated {updated} products with demo threshold values.")
    print("You can now refresh the Smart Inventory overview page.")


if __name__ == "__main__":
    main()
