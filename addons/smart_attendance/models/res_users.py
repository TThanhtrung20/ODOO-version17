from odoo import fields, models


class ResUsers(models.Model):
    _inherit = "res.users"

    attendance_state = fields.Selection(related="employee_id.attendance_state")
    last_check_in = fields.Datetime(related="employee_id.last_check_in")
    last_check_out = fields.Datetime(related="employee_id.last_check_out")
    hours_today = fields.Float(related="employee_id.hours_today")
    hours_previously_today = fields.Float(related="employee_id.hours_previously_today")
    hours_last_month = fields.Float(related="employee_id.hours_last_month")

    def _get_smart_attendance_employee(self):
        """hr.employee linked to this user (systray / attendance)."""
        self.ensure_one()
        if self.employee_id:
            return self.employee_id
        return self.env["hr.employee"].search([
            ("user_id", "=", self.id),
            "|",
            ("company_id", "=", False),
            ("company_id", "in", self.company_ids.ids),
        ], limit=1)

    @property
    def SELF_READABLE_FIELDS(self):
        return super().SELF_READABLE_FIELDS + [
            "attendance_state",
            "last_check_in",
            "last_check_out",
            "hours_today",
            "hours_previously_today",
            "hours_last_month",
        ]
