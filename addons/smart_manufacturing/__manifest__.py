{
    "name": "Smart Manufacturing & Maintenance",
    "version": "18.0.1.0.0",
    "author": "LongDevLor",
    "category": "Manufacturing",
    "summary": "MRP and equipment maintenance integrated with Smart Inventory",
    "license": "LGPL-3",
    "depends": ["mrp", "maintenance", "smart_inventory", "smart_purchase_request"],
    "data": [
        "security/smart_manufacturing_security.xml",
        "views/menu_views.xml",
        "views/maintenance_equipment_views.xml",
    ],
    "installable": True,
    "application": False,
}
