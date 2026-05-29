from odoo import api, fields, models


class ResUsers(models.Model):
    _inherit = "res.users"

    smart_default_warehouse_id = fields.Many2one(
        "stock.warehouse",
        string="Default Warehouse (Smart Inventory)",
        check_company=True,
        help="Default warehouse for component stock and stock alerts in Smart Inventory.",
    )

    @api.model
    def _warehouse_matches_company(self, warehouse, company_id):
        if not warehouse:
            return True
        if not company_id:
            return not warehouse.company_id
        return warehouse.company_id.id in (False, company_id)

    @api.model
    def _get_smart_inventory_warehouse(self, company_id=None):
        """Return a warehouse compatible with the given company (or current company)."""
        if company_id is None:
            company_id = self.env.company.id
        user = self.env.user
        if user.smart_default_warehouse_id and self._warehouse_matches_company(
            user.smart_default_warehouse_id, company_id
        ):
            return user.smart_default_warehouse_id
        if not company_id:
            return self.env["stock.warehouse"]
        domain = [("company_id", "=", company_id)]
        return self.env["stock.warehouse"].search(domain, limit=1)

    @api.model
    def _smart_inventory_enable_variants(self):
        group = self.env.ref("product.group_product_variant", raise_if_not_found=False)
        if group:
            self.search([("share", "=", False)]).write({"groups_id": [(4, group.id)]})

    @api.model
    def _smart_inventory_enable_multi_warehouse(self):
        group = self.env.ref("stock.group_stock_multi_warehouses", raise_if_not_found=False)
        if group:
            self.search([("share", "=", False)]).write({"groups_id": [(4, group.id)]})

    @api.model
    def _smart_inventory_assign_default_warehouse(self):
        warehouse = self.env["stock.warehouse"].search(
            [("company_id", "=", self.env.company.id)],
            limit=1,
        )
        if not warehouse:
            return
        users = self.search([
            ("share", "=", False),
            ("smart_default_warehouse_id", "=", False),
        ])
        users.write({"smart_default_warehouse_id": warehouse.id})
