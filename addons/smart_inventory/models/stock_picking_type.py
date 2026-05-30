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
        types = self.search(
            [("code", "in", self.SMART_INVENTORY_OPERATION_CODES)]
        ).filtered("show_picking_type")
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

        to_receive = sum(
            ready_counts[picking_type.id]
            for picking_type in types
            if picking_type.code == "incoming"
        )
        to_deliver = sum(
            ready_counts[picking_type.id]
            for picking_type in types
            if picking_type.code == "outgoing"
        )
        waiting = sum(waiting_counts.values())
        late = sum(late_counts.values())

        alerts = (
            Product.count_smart_stock_alerts()
            if hasattr(Product, "count_smart_stock_alerts")
            else 0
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
                    "color": picking_type.color,
                }
            )

        return {
            "kpis": [
                {
                    "key": "to_receive",
                    "label": "To Receive",
                    "value": to_receive,
                    "icon": "fa-arrow-down",
                    "tone": "receive",
                    "action_xmlid": "stock.method_action_picking_tree_incoming",
                    "action_context": {"search_default_available": 1},
                },
                {
                    "key": "to_deliver",
                    "label": "To Deliver",
                    "value": to_deliver,
                    "icon": "fa-arrow-up",
                    "tone": "deliver",
                    "action_xmlid": "stock.method_action_picking_tree_outgoing",
                    "action_context": {"search_default_available": 1},
                },
                {
                    "key": "waiting",
                    "label": "Waiting",
                    "value": waiting,
                    "icon": "fa-hourglass-half",
                    "tone": "waiting",
                    "action_xmlid": "stock.action_picking_tree_all",
                    "action_context": {"search_default_waiting": 1},
                },
                {
                    "key": "late",
                    "label": "Late",
                    "value": late,
                    "icon": "fa-clock-o",
                    "tone": "late",
                    "action_xmlid": "stock.action_picking_tree_all",
                    "action_context": {"search_default_late": 1},
                },
                {
                    "key": "alerts",
                    "label": "Stock Alerts",
                    "value": alerts,
                    "icon": "fa-exclamation-triangle",
                    "tone": "alerts",
                    "action_xmlid": "smart_inventory.action_smart_alerts",
                },
            ],
            "quick_links": [
                {
                    "label": "Products",
                    "icon": "fa-cubes",
                    "action_xmlid": "stock.product_template_action_product",
                },
                {
                    "label": "Components",
                    "icon": "fa-puzzle-piece",
                    "action_xmlid": "smart_inventory.action_smart_component_stock",
                },
                {
                    "label": "Replenishment",
                    "icon": "fa-refresh",
                    "action_xmlid": "stock.action_replenishment",
                },
                {
                    "label": "Physical Inventory",
                    "icon": "fa-clipboard",
                    "action_xmlid": "stock.action_view_inventory_tree",
                },
            ],
            "operations": operations,
            "smart_warehouse": self._smart_inventory_overview_warehouse(),
        }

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
