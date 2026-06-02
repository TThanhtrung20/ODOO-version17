from odoo import api, fields, models


class ResUsers(models.Model):
    _inherit = "res.users"

    smart_employee_ids = fields.One2many("smart.hr.employee", "user_id", string="Employees")
    smart_employee_id = fields.Many2one(
        "smart.hr.employee",
        string="Employee",
        compute="_compute_smart_employee_id",
        search="_search_smart_employee_id",
    )

    def _get_smart_attendance_employee(self):
        """Employee linked to this user for the active company (attendance / systray)."""
        self.ensure_one()
        return self.env["smart.hr.employee"].search([
            ("user_id", "=", self.id),
            "|",
            ("company_id", "=", False),
            ("company_id", "in", self.company_ids.ids),
        ], limit=1)

    @api.depends("smart_employee_ids", "company_id", "company_ids")
    def _compute_smart_employee_id(self):
        for user in self:
            user.smart_employee_id = user._get_smart_attendance_employee()

    def _search_smart_employee_id(self, operator, value):
        return [("smart_employee_ids", operator, value)]
