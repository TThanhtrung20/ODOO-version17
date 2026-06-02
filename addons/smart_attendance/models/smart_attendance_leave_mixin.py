from odoo import api, fields, models


class HrEmployeeLeave(models.Model):
    _inherit = "hr.employee"

    leave_request_ids = fields.One2many(
        "smart.attendance.leave.request",
        "employee_id",
        string="Leave requests",
    )
    monthly_leave_quota = fields.Float(
        compute="_compute_monthly_leave_balance",
        string="Monthly leave quota",
    )
    monthly_leave_used = fields.Float(
        compute="_compute_monthly_leave_balance",
        string="Monthly leave used",
    )
    monthly_leave_remaining = fields.Float(
        compute="_compute_monthly_leave_balance",
        string="Monthly leave remaining",
    )

    @api.depends("leave_request_ids.state", "leave_request_ids.request_type", "leave_request_ids.days_count", "leave_request_ids.date_from")
    def _compute_monthly_leave_balance(self):
        Request = self.env["smart.attendance.leave.request"]
        for employee in self:
            quota = employee.company_id.smart_attendance_config().monthly_paid_leave_days
            used = Request._monthly_paid_days_used(employee)
            employee.monthly_leave_quota = quota
            employee.monthly_leave_used = used
            employee.monthly_leave_remaining = max(0.0, quota - used)

    def _smart_attendance_monthly_leave_balance(self, ref_date=None):
        self.ensure_one()
        config = self.company_id.smart_attendance_config()
        used = self.env["smart.attendance.leave.request"]._monthly_paid_days_used(
            self, ref_date, exclude_ids=None
        )
        return max(0.0, config.monthly_paid_leave_days - used)

    def action_smart_leave_requests(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Leave requests",
            "res_model": "smart.attendance.leave.request",
            "view_mode": "tree,form",
            "domain": [("employee_id", "=", self.id)],
            "context": {"default_employee_id": self.id},
        }
