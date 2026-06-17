from ast import literal_eval

from odoo import api, fields, models


class StockPickingType(models.Model):
    _inherit = "stock.picking.type"

    SMART_INVENTORY_OPERATION_CODES = ("incoming", "outgoing", "internal")
    SMART_OPERATION_TITLES = {
        "incoming": "Receipts",
        "outgoing": "Deliveries",
        "internal": "Internal Transfers",
    }

    def _get_action(self, action_xmlid):
        action = super()._get_action(action_xmlid)
        ctx = action.get("context") or {}
        if isinstance(ctx, str):
            try:
                ctx = literal_eval(ctx)
            except (ValueError, SyntaxError):
                ctx = {}
        picking_type_code = ctx.get("restricted_picking_type_code") or self.code
        action["help"] = self.env["stock.picking"]._smart_empty_list_help_markup(
            picking_type_code
        )
        return action

    @api.model
    def get_smart_inventory_overview(self):
        """KPI and operation cards for the Smart Inventory overview dashboard."""
        warehouse_info = self._smart_inventory_overview_warehouse()
        warehouse_id = warehouse_info.get("id")
        types = self._smart_inventory_overview_picking_types(warehouse_id)
        Product = self.env["product.product"]

        ready_counts = self._smart_inventory_count_pickings_by_type(
            types, [("state", "=", "assigned")]
        )
        waiting_counts = self._smart_inventory_count_pickings_by_type(
            types, [("state", "in", ("confirmed", "waiting"))]
        )
        late_counts = self._smart_inventory_count_pickings_by_type(
            types,
            [
                ("state", "in", ("assigned", "waiting", "confirmed")),
                "|",
                ("scheduled_date", "<", fields.Date.context_today(self)),
                ("has_deadline_issue", "=", True),
            ],
        )

        def sum_by_code(counts, code):
            return sum(
                counts[picking_type.id]
                for picking_type in types
                if picking_type.code == code
            )

        receive_ready = sum_by_code(ready_counts, "incoming")
        receive_waiting = sum_by_code(waiting_counts, "incoming")
        deliver_ready = sum_by_code(ready_counts, "outgoing")
        deliver_waiting = sum_by_code(waiting_counts, "outgoing")
        internal_ready = sum_by_code(ready_counts, "internal")
        internal_waiting = sum_by_code(waiting_counts, "internal")

        waiting = sum(waiting_counts.values())
        late = sum(late_counts.values())

        alert_breakdown = (
            Product.get_smart_stock_alert_breakdown()
            if hasattr(Product, "get_smart_stock_alert_breakdown")
            else {"out": 0, "low": 0, "over": 0, "total": 0}
        )
        forecast_summary = (
            Product.get_smart_forecast_summary()
            if hasattr(Product, "get_smart_forecast_summary")
            else {"at_risk": 0, "avg_days": 0.0, "reorder_qty": 0.0}
        )

        operations = []
        for picking_type in types:
            operations.append(
                {
                    "id": picking_type.id,
                    "name": self.SMART_OPERATION_TITLES.get(
                        picking_type.code, picking_type.name
                    ),
                    "warehouse": picking_type.warehouse_id.display_name or "",
                    "code": picking_type.code,
                    "ready": ready_counts[picking_type.id],
                    "waiting": waiting_counts[picking_type.id],
                    "late": late_counts[picking_type.id],
                    "total_open": (
                        ready_counts[picking_type.id]
                        + waiting_counts[picking_type.id]
                    ),
                    "color": picking_type.color,
                }
            )

        return {
            "kpis": [
                {
                    "key": "to_receive",
                    "value": receive_ready,
                    "icon": "fa-arrow-down",
                    "tone": "receive",
                    "action_xmlid": "stock.action_picking_tree_incoming",
                    "action_context": {"search_default_available": 1},
                    "breakdown": [
                        {"key": "ready", "value": receive_ready},
                        {"key": "waiting", "value": receive_waiting},
                    ],
                },
                {
                    "key": "to_deliver",
                    "value": deliver_ready,
                    "icon": "fa-arrow-up",
                    "tone": "deliver",
                    "action_xmlid": "stock.action_picking_tree_outgoing",
                    "action_context": {"search_default_available": 1},
                    "breakdown": [
                        {"key": "ready", "value": deliver_ready},
                        {"key": "waiting", "value": deliver_waiting},
                    ],
                },
                {
                    "key": "waiting",
                    "value": waiting,
                    "icon": "fa-hourglass-half",
                    "tone": "waiting",
                    "action_xmlid": "stock.action_picking_tree_all",
                    "action_context": {"search_default_waiting": 1},
                    "breakdown": [
                        {"key": "incoming", "value": receive_waiting},
                        {"key": "outgoing", "value": deliver_waiting},
                        {"key": "internal", "value": internal_waiting},
                    ],
                },
                {
                    "key": "late",
                    "value": late,
                    "icon": "fa-clock-o",
                    "tone": "late",
                    "action_xmlid": "stock.action_picking_tree_all",
                    "action_context": {"search_default_late": 1},
                    "breakdown": [
                        {"key": "incoming", "value": sum_by_code(late_counts, "incoming")},
                        {"key": "outgoing", "value": sum_by_code(late_counts, "outgoing")},
                        {"key": "internal", "value": sum_by_code(late_counts, "internal")},
                    ],
                },
                {
                    "key": "alerts",
                    "value": alert_breakdown["total"],
                    "icon": "fa-exclamation-triangle",
                    "tone": "alerts",
                    "action_xmlid": "smart_inventory.action_smart_alerts",
                    "breakdown": [
                        {"key": "out", "value": alert_breakdown["out"]},
                        {"key": "low", "value": alert_breakdown["low"]},
                        {"key": "over", "value": alert_breakdown["over"]},
                    ],
                },
                {
                    "key": "forecast",
                    "value": f"{forecast_summary['avg_days']}d",
                    "icon": "fa-line-chart",
                    "tone": "waiting",
                    "action_xmlid": "stock.action_product_stock_view",
                    "breakdown": [
                        {"key": "risk", "value": forecast_summary["at_risk"]},
                        {"key": "days", "value": forecast_summary["avg_days"]},
                    ],
                },
                {
                    "key": "reorder",
                    "value": forecast_summary["reorder_qty"],
                    "icon": "fa-shopping-cart",
                    "tone": "receive",
                    "action_xmlid": "stock.action_replenishment",
                    "breakdown": [
                        {"key": "reorder", "value": forecast_summary["reorder_qty"]},
                    ],
                },
            ],
            "quick_links": [
                {
                    "key": "products",
                    "icon": "fa-cubes",
                    "action_xmlid": "stock.product_template_action_product",
                },
                {
                    "key": "components",
                    "icon": "fa-puzzle-piece",
                    "action_xmlid": "smart_inventory.action_smart_component_stock",
                },
                {
                    "key": "replenishment",
                    "icon": "fa-refresh",
                    "action_xmlid": "stock.action_replenishment",
                },
                {
                    "key": "inventory",
                    "icon": "fa-clipboard",
                    "action_xmlid": "stock.action_view_inventory_tree",
                },
            ],
            "smart_documents": self._smart_inventory_overview_documents(warehouse_id),
            "operations": operations,
            "smart_warehouse": warehouse_info,
        }

    @api.model
    def _smart_inventory_overview_picking_types(self, warehouse_id=False):
        types = self.search(
            [("code", "in", self.SMART_INVENTORY_OPERATION_CODES)]
        ).filtered("show_picking_type")
        if warehouse_id:
            types = types.filtered(lambda picking_type: picking_type.warehouse_id.id == warehouse_id)
        return types

    @api.model
    def _smart_inventory_overview_documents(self, warehouse_id=False):
        """Draft / open Smart inventory documents for the overview cards."""
        wh_domain = [("warehouse_id", "=", warehouse_id)] if warehouse_id else []

        Inbound = self.env["smart.inbound.receipt"]
        Issue = self.env["smart.component.issue"]

        inbound_draft = Inbound.search_count([("state", "=", "draft")] + wh_domain)
        pick_open = Issue.search_count(
            [
                ("issue_type", "=", "production"),
                ("state", "in", ("draft", "partial")),
            ]
            + wh_domain
        )
        pick_draft = Issue.search_count(
            [("issue_type", "=", "production"), ("state", "=", "draft")] + wh_domain
        )
        pick_partial = Issue.search_count(
            [("issue_type", "=", "production"), ("state", "=", "partial")] + wh_domain
        )
        issue_open = Issue.search_count(
            [
                ("issue_type", "!=", "production"),
                ("state", "in", ("draft", "partial")),
            ]
            + wh_domain
        )

        return [
            {
                "key": "inbound",
                "value": inbound_draft,
                "icon": "fa-download",
                "tone": "receive",
                "action_xmlid": "smart_inventory.action_smart_inbound_receipt",
                "action_context": {"search_default_draft": 1},
                "breakdown": [{"key": "draft", "value": inbound_draft}],
            },
            {
                "key": "production_pick",
                "value": pick_open,
                "icon": "fa-industry",
                "tone": "deliver",
                "action_xmlid": "smart_inventory.action_smart_component_issue_production",
                "action_context": {
                    "search_default_production": 1,
                    "search_default_open": 1,
                },
                "breakdown": [
                    {"key": "draft", "value": pick_draft},
                    {"key": "partial", "value": pick_partial},
                ],
            },
            {
                "key": "component_issue",
                "value": issue_open,
                "icon": "fa-sign-out",
                "tone": "waiting",
                "action_xmlid": "smart_inventory.action_smart_component_issue",
                "action_context": {"search_default_open": 1},
                "breakdown": [{"key": "open", "value": issue_open}],
            },
        ]

    @api.model
    def _smart_inventory_overview_warehouse(self):
        warehouse = self.env.user.smart_default_warehouse_id
        if not warehouse:
            warehouse = self.env["res.users"]._get_smart_inventory_warehouse()
        if not warehouse:
            return {"id": False, "name": ""}
        return {"id": warehouse.id, "name": warehouse.display_name}

    def _smart_inventory_count_pickings_by_type(self, picking_types, domain):
        counts = {picking_type.id: 0 for picking_type in picking_types}
        if not picking_types:
            return counts

        grouped = self.env["stock.picking"]._read_group(
            domain
            + [
                ("state", "not in", ("done", "cancel")),
                ("picking_type_id", "in", picking_types.ids),
            ],
            ["picking_type_id"],
            ["__count"],
        )
        counts.update(
            {picking_type.id: count for picking_type, count in grouped}
        )
        return counts

    def action_smart_overview_open(self):
        self.ensure_one()
        action = self.get_stock_picking_action_picking_type()
        action["domain"] = [
            ("picking_type_id", "=", self.id),
            ("state", "in", ("assigned", "waiting", "confirmed")),
        ]
        return action
