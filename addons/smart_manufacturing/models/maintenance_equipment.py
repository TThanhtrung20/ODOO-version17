from odoo import fields, models


class MaintenanceEquipment(models.Model):
    _inherit = "maintenance.equipment"

    smart_equipment_status = fields.Selection(
        [
            ("active", "In Operation"),
            ("maintenance", "Under Maintenance"),
            ("broken", "Out of Order"),
            ("disposed", "Disposed"),
        ],
        string="Equipment Status",
        default="active",
        tracking=True,
        help="Operational status for UC-EQP-03 tracking.",
    )
    smart_asset_code = fields.Char(
        string="Asset Code",
        copy=False,
        help="Internal asset identifier (UC-EQP-02).",
    )
    smart_purchase_request_id = fields.Many2one(
        "smart.purchase.request",
        string="Purchase Request",
        copy=False,
        readonly=True,
    )
