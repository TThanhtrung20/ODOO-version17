from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SmartComponentUnit(models.Model):
    _name = "smart.component.unit"
    _description = "Component Unit (Serial / Device Code)"
    _order = "component_id, unit_code"
    _rec_name = "unit_code"

    component_id = fields.Many2one(
        "smart.component",
        string="Component",
        required=True,
        ondelete="cascade",
        index=True,
    )
    category_id = fields.Many2one(
        related="component_id.category_id",
        store=True,
        readonly=True,
    )
    warehouse_id = fields.Many2one(
        related="component_id.warehouse_id",
        store=True,
        readonly=True,
    )
    model_code = fields.Char(
        string="Model Code",
        index=True,
        help="Shared product/model code (e.g. 15 different models for soil sensors).",
    )
    unit_code = fields.Char(
        string="Unit Serial",
        required=True,
        index=True,
        help="Unique code for each physical item.",
    )
    state = fields.Selection(
        selection=[
            ("in_stock", "In Stock"),
            ("used", "In Use"),
            ("damaged", "Damaged"),
            ("scrapped", "Scrapped"),
        ],
        string="Status",
        default="in_stock",
        required=True,
        index=True,
    )
    product_tmpl_id = fields.Many2one(
        "product.template",
        string="Installed on Product",
        ondelete="set null",
        readonly=True,
    )
    product_id = fields.Many2one(
        "product.product",
        string="Installed on Variant",
        ondelete="set null",
        readonly=True,
    )
    component_line_id = fields.Many2one(
        "smart.product.component.line",
        string="Pick Line",
        ondelete="set null",
        readonly=True,
    )
    note = fields.Char(string="Notes")
    active = fields.Boolean(default=True)

    _sql_constraints = [
        (
            "component_unit_code_unique",
            "unique(component_id, unit_code)",
            "Unit code must be unique per component.",
        ),
    ]

    @api.constrains("state", "product_tmpl_id", "product_id")
    def _check_used_assignment(self):
        for unit in self:
            if unit.state == "used" and unit.component_line_id and not unit.product_tmpl_id:
                raise ValidationError(_("A unit installed on a product must be linked to that product."))

    def _assign_to_product(self, product_tmpl, product, line):
        self.ensure_one()
        if self.state != "in_stock":
            raise ValidationError(
                _("Unit %(code)s is not available (status: %(state)s).")
                % {"code": self.unit_code, "state": dict(self._fields["state"].selection).get(self.state)}
            )
        if line and not product_tmpl:
            product_tmpl = line.product_tmpl_id
        if line and not product:
            product = line.product_id
        self.write(
            {
                "state": "used",
                "product_tmpl_id": product_tmpl.id if product_tmpl else False,
                "product_id": product.id if product else False,
                "component_line_id": line.id if line else False,
            }
        )

    def _return_to_stock(self):
        self.write(
            {
                "state": "in_stock",
                "product_tmpl_id": False,
                "product_id": False,
                "component_line_id": False,
            }
        )
