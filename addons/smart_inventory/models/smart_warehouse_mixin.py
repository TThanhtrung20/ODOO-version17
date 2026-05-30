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
    matches_user_warehouse = fields.Boolean(
        string="Matches User Warehouse",
        compute="_compute_matches_user_warehouse",
        search="_search_matches_user_warehouse",
        help="Technical field for filtering records by the user's default Smart warehouse.",
    )

    @api.model
    def _get_warehouse_domain(self):
        return [("company_id", "in", self.env.companies.ids)]

    @api.depends("warehouse_id")
    def _compute_matches_user_warehouse(self):
        user_wh = self.env.user.smart_default_warehouse_id
        for record in self:
            record.matches_user_warehouse = bool(
                user_wh and record.warehouse_id and record.warehouse_id == user_wh
            )

    @api.model
    def _search_matches_user_warehouse(self, operator, value):
        if operator not in ("=", "!="):
            return NotImplemented
        user_wh = self.env.user.smart_default_warehouse_id
        wants_match = (operator == "=" and value) or (operator == "!=" and not value)
        if not user_wh:
            return [(1, "=", 1)]
        if wants_match:
            return [("warehouse_id", "=", user_wh.id)]
        return [("warehouse_id", "!=", user_wh.id)]
