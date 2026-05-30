from odoo import api, fields, models


class SmartInboundReceipt(models.Model):
    _inherit = "smart.inbound.receipt"

    purchase_request_id = fields.Many2one(
        "smart.purchase.request",
        string="Purchase Request",
        domain="[('state', 'in', ('approved', 'po_created'))]",
        check_company=True,
    )

    @api.onchange("purchase_request_id")
    def _onchange_purchase_request_id(self):
        if not self.purchase_request_id:
            return
        req = self.purchase_request_id
        self.origin = req.name
        if req.vendor_id:
            self.partner_id = req.vendor_id
        if req.warehouse_id:
            self.warehouse_id = req.warehouse_id
            self.picking_type_id = req.warehouse_id.in_type_id
            self._apply_picking_type_locations()
        if req.purchase_order_id:
            self.purchase_order_id = req.purchase_order_id
            self._onchange_purchase_order_id()
        elif req.line_ids:
            line_commands = []
            for line in req.line_ids.filtered("product_id"):
                line_commands.append(
                    (
                        0,
                        0,
                        {
                            "product_id": line.product_id.id,
                            "name": line.name or line.product_id.display_name,
                            "quantity": line.quantity,
                            "product_uom_id": line.product_uom_id.id,
                        },
                    )
                )
            if line_commands:
                self.line_ids = [(5, 0, 0)] + line_commands
