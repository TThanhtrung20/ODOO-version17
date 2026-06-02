from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    smart_attendance_from_systray = fields.Boolean(
        string="Attendance From Systray",
        default=True,
    )
    smart_attendance_config_id = fields.Many2one(
        "smart.attendance.config",
        string="Attendance configuration",
        compute="_compute_smart_attendance_config_id",
    )

    def _compute_smart_attendance_config_id(self):
        Config = self.env["smart.attendance.config"]
        for company in self:
            company.smart_attendance_config_id = Config.search(
                [("company_id", "=", company.id)], limit=1
            )

    def smart_attendance_config(self):
        self.ensure_one()
        return self.env["smart.attendance.config"].get_config(self)
