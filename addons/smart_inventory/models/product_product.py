from datetime import timedelta

from odoo import _, api, fields, models

from .product_compat import (
    product_is_storable,
    product_storable_compute_depends,
    product_storable_domain,
)


class ProductProduct(models.Model):
    _inherit = "product.product"

    smart_component_id = fields.Many2one(
        "smart.component",
        string="Linked Component",
        ondelete="set null",
        copy=False,
        help="When set, purchase receipts update component stock instead of product on-hand.",
    )
    smart_min_qty = fields.Float(string="Min Quantity", default=0)
    smart_max_qty = fields.Float(string="Max Quantity", default=0)
    smart_is_critical = fields.Boolean(string="Critical Item", default=False)
    smart_warehouse_id = fields.Many2one(
        "stock.warehouse",
        string="Smart Warehouse",
        default=lambda self: self._default_smart_warehouse_id(),
    )
    smart_is_storable_compat = fields.Boolean(
        string="Storable (compat)",
        compute="_compute_smart_is_storable_compat",
        search="_search_smart_is_storable_compat",
    )

    @api.depends(lambda self: product_storable_compute_depends(self))
    def _compute_smart_is_storable_compat(self):
        for product in self:
            product.smart_is_storable_compat = product_is_storable(product)

    @api.model
    def _search_smart_is_storable_compat(self, operator, value):
        if operator != "=" or not isinstance(value, bool):
            return NotImplemented
        domain = product_storable_domain(self.env)
        return domain if value else ["!"] + domain

    @api.model
    def _default_smart_warehouse_id(self):
        company_id = self.env.context.get("default_company_id") or self.env.company.id
        warehouse = self.env["res.users"]._get_smart_inventory_warehouse(company_id=company_id)
        return warehouse.id if warehouse else False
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
        "product_id",
        string="Product Components",
    )
    smart_component_usage_count = fields.Integer(compute="_compute_smart_component_usage_count")
    smart_planned_component_count = fields.Integer(compute="_compute_smart_planned_component_count")
    smart_component_issue_count = fields.Integer(compute="_compute_smart_component_issue_count")

    @api.depends("smart_component_line_ids", "smart_component_line_ids.usage_id")
    def _compute_smart_component_usage_count(self):
        for product in self:
            product.smart_component_usage_count = len(
                product.smart_component_line_ids.filtered("is_consumed")
            )

    @api.depends(
        "smart_component_line_ids.is_consumed",
        "smart_component_line_ids.issue_line_id",
    )
    def _compute_smart_planned_component_count(self):
        for product in self:
            product.smart_planned_component_count = len(
                product.smart_component_line_ids.filtered(
                    lambda line: not line.is_consumed and not line.issue_line_id
                )
            )

    @api.depends("product_tmpl_id")
    def _compute_smart_component_issue_count(self):
        Issue = self.env["smart.component.issue"]
        for product in self:
            product.smart_component_issue_count = Issue.search_count(
                ["|", ("product_id", "=", product.id), ("product_tmpl_id", "=", product.product_tmpl_id.id)]
            )

    def _get_smart_qty_available(self):
        self.ensure_one()
        if self.smart_warehouse_id:
            return self.with_context(warehouse_id=self.smart_warehouse_id.id).qty_available
        return self.qty_available

    @api.depends("smart_warehouse_id", "qty_available")
    def _compute_smart_qty_available(self):
        for product in self:
            product.smart_qty_available = product._get_smart_qty_available()

    @api.model
    def _smart_stock_alert_base_domain(self):
        """Products that have configured thresholds and can trigger alerts."""
        return product_storable_domain(self.env) + [
            "|",
            ("smart_min_qty", ">", 0),
            ("smart_is_critical", "=", True),
        ]

    @api.model
    def count_smart_stock_alerts(self):
        return self.get_smart_stock_alert_breakdown()["total"]

    @api.model
    def get_smart_forecast_summary(self):
        """Return a simple forecast summary for the admin dashboard."""
        products = self.search(self._smart_stock_alert_base_domain())
        risk_count = 0
        days_values = []
        reorder_qty = 0.0
        window_days = 30
        since = fields.Datetime.now() - timedelta(days=window_days)

        for product in products:
            qty = product._get_smart_qty_available()
            if qty < (product.smart_min_qty or 0) or qty <= 0:
                risk_count += 1
            reorder = max(0.0, (product.smart_min_qty or 0.0) - qty)
            reorder_qty += reorder

            moves = self.env["stock.move"].search(
                [
                    ("product_id", "=", product.id),
                    ("state", "=", "done"),
                    ("date", ">=", since),
                ],
                order="date asc",
                limit=1000,
            )
            outgoing_qty = sum(
                move.product_qty
                for move in moves
                if move.location_id.usage == "internal"
                and move.location_dest_id.usage != "internal"
            )
            incoming_qty = sum(
                move.product_qty
                for move in moves
                if move.location_id.usage != "internal"
                and move.location_dest_id.usage == "internal"
            )
            net_usage = max(0.0, outgoing_qty - incoming_qty) / float(window_days)
            days_cover = qty / net_usage if net_usage > 0 else 999.0
            if qty > 0:
                days_values.append(days_cover)

        avg_days = round(sum(days_values) / len(days_values), 1) if days_values else 0.0
        return {
            "at_risk": risk_count,
            "avg_days": avg_days,
            "reorder_qty": round(reorder_qty, 2),
            "window_days": window_days,
        }

    @api.model
    def get_smart_stock_alert_breakdown(self):
        """Return alert counts by status for the overview dashboard."""
        products = self.search(self._smart_stock_alert_base_domain())
        counts = {"out": 0, "low": 0, "over": 0}
        for product in products:
            status = product.smart_stock_status
            if status in counts:
                counts[status] += 1
        counts["total"] = counts["out"] + counts["low"] + counts["over"]
        return counts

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

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("product_tmpl_id"):
                tmpl = self.env["product.template"].browse(vals["product_tmpl_id"])
                vals.setdefault("smart_min_qty", tmpl.smart_min_qty)
                vals.setdefault("smart_max_qty", tmpl.smart_max_qty)
                vals.setdefault("smart_is_critical", tmpl.smart_is_critical)
                vals.setdefault("smart_note", tmpl.smart_note)
                if tmpl.smart_warehouse_id:
                    company_id = vals.get("company_id", tmpl.company_id.id)
                    if self.env["res.users"]._warehouse_matches_company(
                        tmpl.smart_warehouse_id, company_id
                    ):
                        vals.setdefault("smart_warehouse_id", tmpl.smart_warehouse_id.id)
        return super().create(vals_list)

    def action_apply_template_smart_defaults(self):
        for product in self:
            tmpl = product.product_tmpl_id
            product.write(
                {
                    "smart_min_qty": tmpl.smart_min_qty,
                    "smart_max_qty": tmpl.smart_max_qty,
                    "smart_is_critical": tmpl.smart_is_critical,
                    "smart_note": tmpl.smart_note,
                    "smart_warehouse_id": tmpl.smart_warehouse_id.id,
                }
            )

    def action_view_component_usage(self):
        self.ensure_one()
        usage_ids = self.smart_component_line_ids.usage_id.ids
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Usage"),
            "res_model": "smart.component.usage",
            "view_mode": "tree",
            "domain": [("id", "in", usage_ids)],
            "context": {
                "default_product_id": self.id,
                "default_product_tmpl_id": self.product_tmpl_id.id,
            },
        }

    def action_create_component_issue(self):
        self.ensure_one()
        lines = self.smart_component_line_ids.filtered(
            lambda line: not line.is_consumed and not line.issue_line_id
        )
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
            "domain": [
                "|",
                ("product_id", "=", self.id),
                ("product_tmpl_id", "=", self.product_tmpl_id.id),
            ],
            "context": {
                "default_product_tmpl_id": self.product_tmpl_id.id,
                "default_product_id": self.id,
            },
        }

    def action_open_component_builder(self):
        self.ensure_one()
        return {
            "type": "ir.actions.client",
            "tag": "smart_component_builder",
            "target": "current",
            "context": {
                "active_model": "product.product",
                "active_id": self.id,
                "smart_product_tmpl_id": self.product_tmpl_id.id,
                "smart_product_id": self.id,
            },
            "params": {
                "product_tmpl_id": self.product_tmpl_id.id,
                "product_id": self.id,
            },
        }
