from odoo import _, models
from odoo.exceptions import UserError


class SmartComponentReceipt(models.Model):
    _inherit = "smart.component.receipt"

    def action_smart_component_scan_wizard(self):
        self.ensure_one()
        if self.state != "draft":
            raise UserError(_("You can only scan on draft component receipts."))
        return self._open_component_scan_wizard()

    def _open_component_scan_wizard(self, message=None):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Scan Component"),
            "res_model": "smart.component.barcode.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_component_receipt_id": self.id,
                "default_last_message": message or "",
            },
        }
