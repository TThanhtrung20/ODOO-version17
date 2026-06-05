from odoo import api, fields, models


class SmartComponentUsage(models.Model):
    _name = "smart.component.usage"
    _description = "Component Usage History"
    _order = "date desc, id desc"

    component_id = fields.Many2one("smart.component", required=True, ondelete="cascade")
    warehouse_id = fields.Many2one(
        "stock.warehouse",
        string="Warehouse",
        related="component_id.warehouse_id",
        store=True,
        readonly=True,
    )
    unit_ids = fields.Many2many(
        "smart.component.unit",
        string="Units Used",
        readonly=True,
    )
    unit_codes_display = fields.Char(
        string="Unit Codes",
        compute="_compute_unit_codes_display",
    )
    product_tmpl_id = fields.Many2one("product.template", string="Product Template", ondelete="set null")
    product_id = fields.Many2one("product.product", string="Product Variant", ondelete="set null")
    quantity = fields.Float(string="Quantity Used", required=True)
    package_count = fields.Integer(string="Packages Used")
    qty_on_hand_after = fields.Float(string="Qty On Hand After")
    package_count_after = fields.Integer(string="Packages Left After")
    date = fields.Datetime(string="Date", default=fields.Datetime.now, required=True)
    note = fields.Char(string="Notes")
    issue_id = fields.Many2one(
        "smart.component.issue",
        string="Component Issue",
        ondelete="set null",
        readonly=True,
        index=True,
    )
    issue_line_id = fields.Many2one(
        "smart.component.issue.line",
        string="Issue Line",
        ondelete="set null",
        readonly=True,
    )
    user_id = fields.Many2one(
        "res.users",
        string="Picked By",
        related="issue_id.user_id",
        store=True,
        readonly=True,
    )
    production_reference = fields.Char(
        string="Production Order",
        related="issue_id.production_reference",
        store=True,
        readonly=True,
    )
    issue_type = fields.Selection(
        related="issue_id.issue_type",
        store=True,
        readonly=True,
    )

    @api.depends("unit_ids", "unit_ids.unit_code")
    def _compute_unit_codes_display(self):
        for usage in self:
            usage.unit_codes_display = ", ".join(usage.unit_ids.mapped("unit_code"))
