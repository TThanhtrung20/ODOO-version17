{
    "name": "Smart Procurement",
    "version": "1.0.2",
    "author": "LongDevLor",
    "category": "Inventory/Purchase",
    "summary": "Purchase and vendor menus integrated with Smart Inventory",
    "license": "LGPL-3",
    "depends": ["purchase", "purchase_stock", "smart_inventory"],
    "data": [
        "security/smart_procurement_security.xml",
        "views/res_users_views.xml",
        "views/menu_views.xml",
    ],
    "installable": True,
    "application": False,
}
