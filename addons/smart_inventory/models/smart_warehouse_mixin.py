from odoo import api, fields, models


class SmartWarehouseMixin(models.AbstractModel):
    _name = "smart.warehouse.mixin"
    _description = "Smart Inventory Warehouse Mixin"

    warehouse_id = fields.Many2one(
        "stock.warehouse",
        string="Warehouse",
        default=lambda self: self.env["res.users"]._get_smart_inventory_warehouse(),
        check_company=True,
        index=True,
    )

    @api.model
    def _get_warehouse_domain(self):
        return [("company_id", "in", self.env.companies.ids)]
