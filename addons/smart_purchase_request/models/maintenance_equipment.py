from odoo import fields, models


class MaintenanceEquipment(models.Model):
    _inherit = "maintenance.equipment"

    smart_purchase_request_id = fields.Many2one(
        "smart.purchase.request",
        string="Purchase Request",
        copy=False,
        readonly=True,
        index=True,
    )
