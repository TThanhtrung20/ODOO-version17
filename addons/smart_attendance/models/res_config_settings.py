from odoo import api, fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        company_id = res.get("company_id") or self.env.company.id
        self.env["res.company"].browse(company_id).smart_attendance_config()
        return res

    smart_attendance_from_systray = fields.Boolean(
        related="company_id.smart_attendance_from_systray",
        readonly=False,
    )
    smart_attendance_config_id = fields.Many2one(
        related="company_id.smart_attendance_config_id",
    )
    smart_attendance_work_hours_per_day = fields.Float(
        related="smart_attendance_config_id.work_hours_per_day",
        readonly=False,
    )
    smart_attendance_schedule_enforcement = fields.Selection(
        related="smart_attendance_config_id.schedule_enforcement",
        readonly=False,
    )
    smart_attendance_late_tolerance = fields.Integer(
        related="smart_attendance_config_id.late_tolerance_minutes",
        readonly=False,
    )
    smart_attendance_block_holiday = fields.Boolean(
        related="smart_attendance_config_id.block_check_in_on_holiday",
        readonly=False,
    )
    smart_attendance_block_rest_day = fields.Boolean(
        related="smart_attendance_config_id.block_check_in_on_rest_day",
        readonly=False,
    )
    smart_attendance_monthly_paid_leave = fields.Float(
        related="smart_attendance_config_id.monthly_paid_leave_days",
        readonly=False,
    )

    def action_open_smart_attendance_config(self):
        config = self.company_id.smart_attendance_config()
        return {
            "type": "ir.actions.act_window",
            "name": "Attendance configuration",
            "res_model": "smart.attendance.config",
            "res_id": config.id,
            "view_mode": "form",
            "target": "current",
        }
