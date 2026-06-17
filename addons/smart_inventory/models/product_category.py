from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

from .product_compat import product_storable_domain, template_storable_domain


class ProductCategory(models.Model):
    _inherit = "product.category"

    smart_default_min_qty = fields.Float(
        string="Default Min Quantity",
        help="Default Smart Inventory minimum quantity for products in this category.",
    )
    smart_default_max_qty = fields.Float(
        string="Default Max Quantity",
        help="Default Smart Inventory maximum quantity for products in this category. Keep 0 for no maximum.",
    )
    smart_default_is_critical = fields.Boolean(
        string="Default Critical Item",
        help="Mark new products in this category as critical by default.",
    )
    smart_default_note = fields.Text(
        string="Default Inventory Note",
        translate=True,
    )
    smart_threshold_product_count = fields.Integer(
        string="Smart Products",
        compute="_compute_smart_threshold_product_count",
    )

    @api.constrains("smart_default_min_qty", "smart_default_max_qty")
    def _check_smart_thresholds(self):
        for category in self:
            if category.smart_default_min_qty < 0 or category.smart_default_max_qty < 0:
                raise ValidationError(_("Smart Inventory quantities cannot be negative."))
            if (
                category.smart_default_max_qty
                and category.smart_default_max_qty < category.smart_default_min_qty
            ):
                raise ValidationError(_("Default Max Quantity must be greater than Default Min Quantity."))

    @api.depends("child_id", "product_count")
    def _compute_smart_threshold_product_count(self):
        ProductTemplate = self.env["product.template"]
        storable_domain = template_storable_domain(self.env)
        for category in self:
            category.smart_threshold_product_count = ProductTemplate.search_count(
                storable_domain + [("categ_id", "child_of", category.id)]
            )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            parent_id = vals.get("parent_id")
            if not parent_id:
                continue
            parent = self.browse(parent_id)
            vals.setdefault("smart_default_min_qty", parent.smart_default_min_qty)
            vals.setdefault("smart_default_max_qty", parent.smart_default_max_qty)
            vals.setdefault("smart_default_is_critical", parent.smart_default_is_critical)
            if parent.smart_default_note:
                vals.setdefault("smart_default_note", parent.smart_default_note)
        return super().create(vals_list)

    def _smart_prepare_product_threshold_vals(self):
        self.ensure_one()
        vals = {
            "smart_min_qty": self.smart_default_min_qty,
            "smart_max_qty": self.smart_default_max_qty,
            "smart_is_critical": self.smart_default_is_critical,
        }
        if self.smart_default_note:
            vals["smart_note"] = self.smart_default_note
        return vals

    def action_smart_apply_thresholds(self):
        total_templates = 0
        total_variants = 0
        ProductTemplate = self.env["product.template"]
        ProductProduct = self.env["product.product"]

        for category in self:
            vals = category._smart_prepare_product_threshold_vals()
            templates = ProductTemplate.search(
                template_storable_domain(self.env) + [("categ_id", "child_of", category.id)]
            )
            variants = ProductProduct.search(
                product_storable_domain(self.env) + [("product_tmpl_id", "in", templates.ids)]
            )
            templates.write(vals)
            variants.write(vals)
            total_templates += len(templates)
            total_variants += len(variants)

        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Smart Inventory"),
                "message": _(
                    "Applied category thresholds to %(templates)s product templates and %(variants)s variants.",
                    templates=total_templates,
                    variants=total_variants,
                ),
                "type": "success",
                "sticky": False,
            },
        }
