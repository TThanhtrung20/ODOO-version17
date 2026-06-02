from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    smart_attendance_from_systray = fields.Boolean(
        related="company_id.smart_attendance_from_systray",
        readonly=False,
    )
