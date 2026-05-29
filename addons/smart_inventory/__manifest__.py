{
    "name": "Smart Inventory",
    "version": "18.0.8.0.2",
    "author": "LongDevLor",
    "category": "Inventory/Inventory",
    "summary": "Smart warehouse, component categories and stock tracking",
    "license": "LGPL-3",
    "depends": ["stock"],
    "data": [
        "security/ir.model.access.csv",
        "data/product_variant_group.xml",
        "data/warehouse_group.xml",
        "data/component_category_data.xml",
        "data/component_unit_init.xml",
        "data/demo_sensor_components.xml",
        "views/component_category_views.xml",
        "views/component_unit_views.xml",
        "views/component_views.xml",
        "views/overview_views.xml",
        "views/product_views.xml",
        "views/res_users_views.xml",
        "views/menu_views.xml"
    ],
    "installable": True,
    "application": True
}
