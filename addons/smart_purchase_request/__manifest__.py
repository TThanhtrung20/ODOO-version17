{
    "name": "Smart Purchase Request",
    "version": "18.0.1.2.0",
    "author": "LongDevLor",
    "category": "Inventory/Purchase",
    "summary": "Purchase and equipment requests with approval workflow (UC-PUR-01, UC-EQP-01)",
    "license": "LGPL-3",
    "depends": ["mail", "purchase", "purchase_stock", "maintenance", "smart_procurement", "smart_inventory"],
    "data": [
        "security/ir.model.access.csv",
        "security/smart_purchase_request_security.xml",
        "data/ir_sequence_data.xml",
        "views/smart_purchase_request_views.xml",
        "views/menu_views.xml",
        "wizard/smart_nvlsx_import_wizard_views.xml",
    ],
    "installable": True,
    "application": False,
}
