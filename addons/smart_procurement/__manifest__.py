{
    "name": "Smart Procurement",
    "version": "18.0.1.0.1",
    "author": "LongDevLor",
    "category": "Inventory/Purchase",
    "summary": "Purchase and vendor menus integrated with Smart Inventory",
    "license": "LGPL-3",
    "depends": ["purchase", "purchase_stock", "smart_inventory"],
    "data": [
        "security/smart_procurement_security.xml",
        "views/menu_views.xml",
    ],
    "installable": True,
    "application": False,
}
