from odoo import fields, models


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    smart_purchase_request_id = fields.Many2one(
        "smart.purchase.request",
        string="Purchase Request",
        copy=False,
        index=True,
    )
