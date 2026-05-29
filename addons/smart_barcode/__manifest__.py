{
    "name": "Smart Barcode",
    "version": "18.0.1.0.1",
    "author": "LongDevLor",
    "category": "Inventory/Inventory",
    "summary": "Free barcode scanning for transfers (Community)",
    "license": "LGPL-3",
    "depends": ["stock", "smart_inventory"],
    "data": [
        "security/ir.model.access.csv",
        "wizard/smart_barcode_scan_wizard_views.xml",
        "views/stock_picking_views.xml",
        "views/menu_views.xml",
    ],
    "installable": True,
    "application": False,
}
