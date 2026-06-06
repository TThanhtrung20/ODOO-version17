from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class PurchaseOrderLine(models.Model):
    _inherit = "purchase.order.line"

    smart_component_id = fields.Many2one(
        "smart.component",
        string="Component",
        ondelete="restrict",
        domain="[('active', '=', True)]",
        help="Select a Smart Inventory component to purchase. Stock is received via Inbound Receipts.",
    )

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if res.get("display_type"):
            res.setdefault("product_qty", 0.0)
        elif "product_qty" in fields_list:
            res.setdefault("product_qty", 1.0)
        return res

    @api.model_create_multi
    def create(self, vals_list):
        prepared = []
        for vals in vals_list:
            vals = dict(vals)
            if vals.get("display_type"):
                vals.setdefault("product_qty", 0.0)
            elif not vals.get("product_qty"):
                vals.setdefault("product_qty", 1.0)
            if vals.get("smart_component_id") and not vals.get("product_id"):
                component = self.env["smart.component"].browse(vals["smart_component_id"])
                product = component._ensure_purchase_product()
                vals["product_id"] = product.id
                vals.setdefault("name", component.name)
            prepared.append(vals)
        return super().create(prepared)

    @api.onchange("smart_component_id")
    def _onchange_smart_component_id(self):
        for line in self:
            if not line.smart_component_id:
                continue
            product = line.smart_component_id._ensure_purchase_product()
            line.product_id = product
            line.name = line.smart_component_id.name
            if line.smart_component_id.standard_price:
                line.price_unit = line.smart_component_id.standard_price

    @api.onchange("product_id")
    def _onchange_product_id_smart_component(self):
        for line in self:
            if line.product_id and line.product_id.smart_component_id:
                line.smart_component_id = line.product_id.smart_component_id

    @api.constrains("smart_component_id", "product_id")
    def _check_smart_component_product(self):
        for line in self:
            if not line.smart_component_id or not line.product_id:
                continue
            linked = line.product_id.smart_component_id
            if linked and linked != line.smart_component_id:
                raise ValidationError(
                    _("The selected product is linked to another component.")
                )

    def _create_stock_moves(self, picking):
        """Component PO lines are received into smart.component stock, not stock.quant."""
        return super(
            PurchaseOrderLine, self.filtered(lambda line: not line.smart_component_id)
        )._create_stock_moves(picking)
