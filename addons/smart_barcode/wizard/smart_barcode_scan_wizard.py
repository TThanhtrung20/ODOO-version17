from odoo import _, fields, models


class SmartBarcodeScanWizard(models.TransientModel):
    _name = "smart.barcode.scan.wizard"
    _description = "Barcode Scan Wizard"

    picking_id = fields.Many2one("stock.picking", string="Transfer", required=True, readonly=True)
    barcode = fields.Char(string="Barcode / Serial", required=True)
    last_message = fields.Text(string="Last result", readonly=True)

    def action_scan(self):
        self.ensure_one()
        message = self.picking_id.smart_process_barcode(self.barcode)
        self.picking_id.smart_last_scan_message = message
        return self.picking_id._smart_open_scan_wizard(message=message)

    def action_done(self):
        return {"type": "ir.actions.act_window_close"}
