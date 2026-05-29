from odoo import models


class StockPicking(models.Model):
    _inherit = "stock.picking"

    def _action_done(self):
        res = super()._action_done()
        incoming = self.filtered(
            lambda p: p.state == "done" and p.picking_type_code == "incoming"
        )
        for picking in incoming:
            request = picking._smart_get_purchase_request()
            if not request or request.state not in ("po_created", "done"):
                continue
            if request.request_type == "equipment":
                request._register_equipment_from_picking(picking)
            else:
                request._mark_done_if_fully_received(picking)
        return res

    def _smart_get_purchase_request(self):
        self.ensure_one()
        if self.purchase_id and self.purchase_id.smart_purchase_request_id:
            return self.purchase_id.smart_purchase_request_id
        if self.origin:
            return self.env["smart.purchase.request"].search(
                [("name", "=", self.origin.split(",")[0].strip())],
                limit=1,
            )
        return self.env["smart.purchase.request"]
