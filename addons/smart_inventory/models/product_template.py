from odoo import _, api, fields, models

from .product_compat import (
    template_is_storable,
    template_storable_compute_depends,
    template_storable_domain,
)


class ProductTemplate(models.Model):
    _inherit = "product.template"

    @api.model
    def _smart_length_uom(self):
        return self.env.ref("uom.product_uom_meter", raise_if_not_found=False)

    @api.model
    def _smart_unit_uom(self):
        return self.env.ref("uom.product_uom_unit", raise_if_not_found=False)

    @api.model
    def _smart_name_suggests_length_uom(self, name):
        text = (name or "").casefold()
        return any(keyword in text for keyword in ("day ", "day dien", "day cap", "dây", "cáp", "cable", "wire"))

    @api.model
    def _smart_apply_length_uom_defaults(self, vals):
        if not self._smart_name_suggests_length_uom(vals.get("name")):
            return vals
        meter = self._smart_length_uom()
        unit = self._smart_unit_uom()
        if not meter:
            return vals
        vals = dict(vals)
        current_uom_id = vals.get("uom_id")
        current_po_uom_id = vals.get("uom_po_id")
        if not current_uom_id or (unit and current_uom_id == unit.id):
            vals["uom_id"] = meter.id
        if not current_po_uom_id or (unit and current_po_uom_id == unit.id):
            vals["uom_po_id"] = vals.get("uom_id", meter.id)
        return vals

    @api.model
    def _smart_apply_category_threshold_defaults(self, vals):
        category_id = vals.get("categ_id")
        if not category_id:
            return vals
        category = self.env["product.category"].browse(category_id).exists()
        if not category:
            return vals
        vals = dict(vals)
        for field_name, value in category._smart_prepare_product_threshold_vals().items():
            vals.setdefault(field_name, value)
        return vals

    smart_is_storable_compat = fields.Boolean(
        string="Storable (compat)",
        compute="_compute_smart_is_storable_compat",
        search="_search_smart_is_storable_compat",
    )

    @api.depends(lambda self: template_storable_compute_depends(self.env))
    def _compute_smart_is_storable_compat(self):
        for template in self:
            template.smart_is_storable_compat = template_is_storable(template)

    @api.model
    def _search_smart_is_storable_compat(self, operator, value):
        if operator != "=" or not isinstance(value, bool):
            return NotImplemented
        domain = template_storable_domain(self.env)
        return domain if value else ["!"] + domain

    smart_min_qty = fields.Float(
        string="Min Quantity",
        default=0,
        help="Alert when on-hand quantity falls below this level.",
    )
    smart_max_qty = fields.Float(
        string="Max Quantity",
        default=0,
        help="Alert when on-hand quantity exceeds this level (0 = no limit).",
    )
    smart_is_critical = fields.Boolean(
        string="Critical Item",
        help="Mark items that must never run out of stock.",
    )
    smart_warehouse_id = fields.Many2one(
        "stock.warehouse",
        string="Smart Warehouse",
        default=lambda self: self._default_smart_warehouse_id(),
        help="Stock status and on-hand quantity are calculated for this warehouse.",
    )
    smart_qty_available = fields.Float(
        string="On Hand (Warehouse)",
        compute="_compute_smart_qty_available",
    )
    smart_stock_status = fields.Selection(
        selection=[
            ("ok", "OK"),
            ("low", "Low Stock"),
            ("out", "Out of Stock"),
            ("over", "Overstock"),
        ],
        string="Stock Status",
        compute="_compute_smart_stock_status",
        search="_search_smart_stock_status",
    )
    smart_note = fields.Text(string="Inventory Note", translate=True)
    smart_component_line_ids = fields.One2many(
        "smart.product.component.line",
        "product_tmpl_id",
        string="Shared Components",
        domain=[("product_id", "=", False)],
    )
    smart_variant_component_line_ids = fields.One2many(
        "smart.product.component.line",
        "product_tmpl_id",
        string="Variant Components",
        domain=[("product_id", "!=", False)],
    )
    smart_variant_component_count = fields.Integer(compute="_compute_smart_variant_component_count")
    smart_component_usage_count = fields.Integer(compute="_compute_smart_component_usage_count")
    smart_planned_component_count = fields.Integer(compute="_compute_smart_planned_component_count")
    smart_component_issue_count = fields.Integer(compute="_compute_smart_component_issue_count")

    @api.model
    def _default_smart_warehouse_id(self):
        company_id = self.env.context.get("default_company_id") or self.env.company.id
        warehouse = self.env["res.users"]._get_smart_inventory_warehouse(company_id=company_id)
        return warehouse.id if warehouse else False

    def _smart_warehouse_for_company(self, company_id=None):
        company_id = company_id if company_id is not None else self.company_id.id
        if self.smart_warehouse_id and self.env["res.users"]._warehouse_matches_company(
            self.smart_warehouse_id, company_id
        ):
            return self.smart_warehouse_id
        return self.env["res.users"]._get_smart_inventory_warehouse(company_id=company_id)

    @api.onchange("company_id")
    def _onchange_company_id_smart_warehouse(self):
        self.smart_warehouse_id = self._smart_warehouse_for_company(self.company_id.id)

    @api.model_create_multi
    def create(self, vals_list):
        users = self.env["res.users"]
        prepared = []
        for vals in vals_list:
            vals = self._smart_apply_length_uom_defaults(vals)
            vals = self._smart_apply_category_threshold_defaults(vals)
            company_id = vals.get("company_id", self.env.company.id)
            wh_id = vals.get("smart_warehouse_id")
            if wh_id:
                wh = self.env["stock.warehouse"].browse(wh_id)
                if not users._warehouse_matches_company(wh, company_id):
                    vals["smart_warehouse_id"] = False
            if not vals.get("smart_warehouse_id") and company_id:
                wh = users._get_smart_inventory_warehouse(company_id=company_id)
                if wh:
                    vals["smart_warehouse_id"] = wh.id
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        if vals.get("name") and "uom_id" not in vals and "uom_po_id" not in vals:
            unit = self._smart_unit_uom()
            if unit and all(product.uom_id.id == unit.id for product in self):
                vals = self._smart_apply_length_uom_defaults(vals)
        if "smart_warehouse_id" in vals and vals["smart_warehouse_id"]:
            company_id = vals.get("company_id")
            if company_id is None and len(self) == 1:
                company_id = self.company_id.id
            if company_id is not None:
                wh = self.env["stock.warehouse"].browse(vals["smart_warehouse_id"])
                if not self.env["res.users"]._warehouse_matches_company(wh, company_id):
                    vals = dict(vals, smart_warehouse_id=False)
        res = super().write(vals)
        if "company_id" in vals:
            for product in self:
                if product.smart_warehouse_id and not self.env["res.users"]._warehouse_matches_company(
                    product.smart_warehouse_id, product.company_id.id
                ):
                    product.smart_warehouse_id = product._smart_warehouse_for_company(product.company_id.id)
        return res

    @api.depends("product_variant_ids.smart_component_line_ids")
    def _compute_smart_variant_component_count(self):
        for product in self:
            product.smart_variant_component_count = sum(
                len(v.smart_component_line_ids) for v in product.product_variant_ids
            )

    @api.depends(
        "smart_component_line_ids",
        "smart_component_line_ids.usage_id",
        "product_variant_ids.smart_component_line_ids.usage_id",
    )
    def _compute_smart_component_usage_count(self):
        for product in self:
            usage_ids = product.smart_component_line_ids.usage_id
            for variant in product.product_variant_ids:
                usage_ids |= variant.smart_component_line_ids.usage_id
            product.smart_component_usage_count = len(usage_ids)

    @api.depends(
        "smart_component_line_ids.is_consumed",
        "smart_component_line_ids.issue_line_id",
        "product_variant_ids.smart_component_line_ids.is_consumed",
        "product_variant_ids.smart_component_line_ids.issue_line_id",
    )
    def _compute_smart_planned_component_count(self):
        for product in self:
            tmpl_lines = product.smart_component_line_ids.filtered(
                lambda line: not line.is_consumed and not line.issue_line_id
            )
            variant_lines = self.env["smart.product.component.line"]
            for variant in product.product_variant_ids:
                variant_lines |= variant.smart_component_line_ids.filtered(
                    lambda line: not line.is_consumed and not line.issue_line_id
                )
            product.smart_planned_component_count = len(tmpl_lines | variant_lines)

    @api.depends("smart_component_line_ids.issue_line_id.issue_id")
    def _compute_smart_component_issue_count(self):
        Issue = self.env["smart.component.issue"]
        for product in self:
            product.smart_component_issue_count = Issue.search_count(
                [("product_tmpl_id", "=", product.id)]
            )

    def action_view_component_usage(self):
        self.ensure_one()
        usage_ids = self.smart_component_line_ids.usage_id.ids
        for variant in self.product_variant_ids:
            usage_ids += variant.smart_component_line_ids.usage_id.ids
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Usage"),
            "res_model": "smart.component.usage",
            "view_mode": "tree",
            "domain": [("id", "in", usage_ids)],
        }

    def action_view_variants(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Product Variants"),
            "res_model": "product.product",
            "view_mode": "tree,form",
            "domain": [("product_tmpl_id", "=", self.id)],
            "context": {"default_product_tmpl_id": self.id},
        }

    def _get_planned_component_lines(self):
        self.ensure_one()
        lines = self.smart_component_line_ids.filtered(
            lambda line: not line.is_consumed and not line.issue_line_id
        )
        if self.product_variant_count > 1:
            for variant in self.product_variant_ids:
                lines |= variant.smart_component_line_ids.filtered(
                    lambda line: not line.is_consumed and not line.issue_line_id
                )
        return lines

    def action_create_component_issue(self):
        self.ensure_one()
        lines = self._get_planned_component_lines()
        Issue = self.env["smart.component.issue"]
        issue = Issue.create(Issue._prepare_from_product_component_lines(lines))
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Issue"),
            "res_model": "smart.component.issue",
            "view_mode": "form",
            "res_id": issue.id,
        }

    def action_view_component_issues(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Issues"),
            "res_model": "smart.component.issue",
            "view_mode": "tree,form",
            "domain": [("product_tmpl_id", "=", self.id)],
            "context": {"default_product_tmpl_id": self.id},
        }

    def action_open_component_builder(self):
        self.ensure_one()
        return {
            "type": "ir.actions.client",
            "tag": "smart_component_builder",
            "target": "current",
            "context": {
                "active_model": "product.template",
                "active_id": self.id,
                "smart_product_tmpl_id": self.id,
                "smart_product_id": False,
            },
            "params": {
                "product_tmpl_id": self.id,
                "product_id": False,
            },
        }

    def _get_smart_qty_available(self):
        self.ensure_one()
        if self.smart_warehouse_id:
            return self.with_context(warehouse_id=self.smart_warehouse_id.id).qty_available
        return self.qty_available

    @api.depends("smart_warehouse_id", "qty_available")
    def _compute_smart_qty_available(self):
        for product in self:
            product.smart_qty_available = product._get_smart_qty_available()

    def _smart_is_stock_tracked(self):
        self.ensure_one()
        return (
            self.smart_is_critical
            or self.smart_min_qty > 0
            or self.smart_max_qty > 0
        )

    @api.depends(
        "smart_warehouse_id",
        "smart_min_qty",
        "smart_max_qty",
        "smart_is_critical",
        "qty_available",
        "product_variant_ids.qty_available",
    )
    def _compute_smart_stock_status(self):
        for product in self:
            if not product._smart_is_stock_tracked():
                product.smart_stock_status = "ok"
                continue
            qty = product._get_smart_qty_available()
            if qty <= 0:
                product.smart_stock_status = "out"
            elif product.smart_min_qty and qty < product.smart_min_qty:
                product.smart_stock_status = "low"
            elif product.smart_max_qty > 0 and qty > product.smart_max_qty:
                product.smart_stock_status = "over"
            else:
                product.smart_stock_status = "ok"

    def _search_smart_stock_status(self, operator, value):
        if operator not in ("=", "in"):
            return []
        values = value if isinstance(value, (list, tuple)) else [value]
        matched = self.search([]).filtered(lambda p: p.smart_stock_status in values)
        return [("id", "in", matched.ids)]
