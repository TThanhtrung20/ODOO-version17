from ast import literal_eval

from odoo import models


class IrActionsActWindow(models.Model):
    _inherit = "ir.actions.act_window"

    _SMART_WAREHOUSE_MODELS = frozenset(
        {
            "smart.component",
            "smart.component.issue",
            "smart.component.receipt",
            "smart.inbound.receipt",
        }
    )

    def _smart_inventory_merge_action_context(self, action):
        if action.get("res_model") not in self._SMART_WAREHOUSE_MODELS:
            return action
        user_wh = self.env.user.smart_default_warehouse_id
        if not user_wh:
            return action
        ctx = action.get("context") or {}
        if isinstance(ctx, str):
            try:
                ctx = literal_eval(ctx)
            except (ValueError, SyntaxError):
                ctx = {}
        ctx = dict(ctx)
        ctx.setdefault("search_default_my_warehouse", 1)
        ctx.setdefault("default_warehouse_id", user_wh.id)
        # Odoo 17+ search panel expects an iterable of value ids, not a scalar.
        ctx.setdefault("searchpanel_default_warehouse_id", [user_wh.id])
        action["context"] = ctx
        return action

    def read(self, fields=None, load="_classic_read"):
        actions = super().read(fields=fields, load=load)
        if fields is not None and "context" not in fields:
            return actions
        for action in actions:
            self._smart_inventory_merge_action_context(action)
        return actions
