from odoo import _, api, fields, models


def _supplier_code_from_partner(partner):
    """Supplier code shown as Mã nhà cung cấp / Vendor Reference on PO."""
    if not partner:
        return False
    return partner.ref or partner.vat or partner.company_registry or False


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    smart_purchase_request_id = fields.Many2one(
        "smart.purchase.request",
        string="Purchase Request",
        copy=False,
        index=True,
    )

    @api.onchange("partner_id")
    def _onchange_partner_id_supplier_code(self):
        if self.partner_id:
            code = _supplier_code_from_partner(self.partner_id)
            if code:
                self.partner_ref = code

    def action_view_smart_purchase_request(self):
        self.ensure_one()
        if not self.smart_purchase_request_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Purchase Request"),
            "res_model": "smart.purchase.request",
            "res_id": self.smart_purchase_request_id.id,
            "view_mode": "form",
            "target": "current",
        }
