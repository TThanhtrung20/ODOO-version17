from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SmartBarcodeScanWizard(models.TransientModel):
    _name = "smart.barcode.scan.wizard"
    _description = "Barcode Scan Wizard"

    picking_id = fields.Many2one("stock.picking", string="Transfer", required=True, readonly=True)
    product_id = fields.Many2one("product.product", string="Product")
    product_uom_id = fields.Many2one(
        "uom.uom",
        string="Unit",
        related="product_id.uom_id",
        readonly=True,
    )
    quantity = fields.Float(string="Quantity", default=1.0, required=True)
    barcode = fields.Char(string="Barcode / Serial")
    last_message = fields.Text(string="Last result", readonly=True)

    @api.constrains("quantity")
    def _check_quantity(self):
        for wizard in self:
            if wizard.quantity <= 0:
                raise ValidationError(_("Quantity must be greater than zero."))

    def action_scan(self):
        self.ensure_one()
        if self.product_id:
            message = self.picking_id._smart_add_product_move(self.product_id, qty=self.quantity)
        else:
            if not (self.barcode or "").strip():
                raise ValidationError(_("Select a product or scan a barcode before adding."))
            message = self.picking_id.smart_process_barcode(self.barcode, qty=self.quantity)
        self.picking_id.smart_last_scan_message = message
        return self.picking_id._smart_open_scan_wizard(message=message)

    def action_done(self):
        return {"type": "ir.actions.act_window_close"}
