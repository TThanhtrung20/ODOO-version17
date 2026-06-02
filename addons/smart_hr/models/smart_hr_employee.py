from odoo import _, api, fields, models
from odoo.addons.base.models.res_partner import _tz_get
from odoo.exceptions import ValidationError


class SmartHrEmployee(models.Model):
    _name = "smart.hr.employee"
    _description = "Employee"
    _inherit = ["mail.thread", "mail.activity.mixin", "smart.hr.sync.mixin"]
    _order = "name"

    name = fields.Char(required=True, tracking=True)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
    )
    department_id = fields.Many2one("smart.hr.department", tracking=True)
    job_id = fields.Many2one("smart.hr.job", string="Job Position", tracking=True)
    parent_id = fields.Many2one("smart.hr.employee", string="Manager", tracking=True)
    child_ids = fields.One2many("smart.hr.employee", "parent_id", string="Direct Reports")
    user_id = fields.Many2one("res.users", string="User", ondelete="restrict", tracking=True)
    work_phone = fields.Char(string="Work Phone")
    mobile_phone = fields.Char(string="Work Mobile")
    work_email = fields.Char(string="Work Email")
    barcode = fields.Char(string="Badge ID", copy=False)
    pin = fields.Char(string="PIN", groups="smart_hr.group_smart_hr_user", copy=False)
    tz = fields.Selection(
        _tz_get,
        string="Timezone",
        default=lambda self: self.env.user.tz or "UTC",
    )
    image_1920 = fields.Image(max_width=1920, max_height=1920)
    image_128 = fields.Image(
        related="image_1920",
        max_width=128,
        max_height=128,
        store=True,
        string="Avatar",
    )
    job_title = fields.Char(string="Job Title")
    hr_employee_id = fields.Many2one(
        "hr.employee",
        string="Odoo HR Employee",
        copy=False,
        index=True,
        groups="smart_hr.group_smart_hr_manager",
    )

    _sql_constraints = [
        (
            "user_company_uniq",
            "unique(user_id, company_id)",
            "A user cannot be linked to more than one employee in the same company.",
        ),
        (
            "barcode_company_uniq",
            "unique(barcode, company_id)",
            "The badge ID must be unique per company.",
        ),
        (
            "hr_employee_uniq",
            "unique(hr_employee_id)",
            "Each Odoo HR employee can only be linked once in Smart HR.",
        ),
    ]

    def _sync_to_hr_employee(self):
        if self._sync_skip() or "hr.employee" not in self.env:
            return
        HrEmployee = self.env["hr.employee"]
        for emp in self:
            vals = self._sync_vals_employee_smart_to_hr(emp)
            if emp.hr_employee_id:
                emp.hr_employee_id.with_context(smart_hr_sync_skip=True).write(vals)
            else:
                hr = HrEmployee.with_context(smart_hr_sync_skip=True).create(vals)
                emp.with_context(smart_hr_sync_skip=True).write({"hr_employee_id": hr.id})

    @api.model
    def action_sync_all_from_hr(self):
        if "hr.employee" not in self.env:
            raise ValidationError(_("Odoo Employees (hr) module is required for sync."))
        self.env["hr.department"].search([])._ensure_smart_department()
        self.env["hr.job"].search([])._ensure_smart_job()
        self.env["hr.employee"].search([])._ensure_smart_employee()
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Synchronized"),
                "message": _("HR and Smart HR employee data are now aligned."),
                "type": "success",
                "sticky": False,
                "next": {"type": "ir.actions.client", "tag": "reload"},
            },
        }

    @api.constrains("user_id", "company_id")
    def _check_user_company(self):
        for employee in self:
            if not employee.user_id:
                continue
            duplicate = self.search_count([
                ("id", "!=", employee.id),
                ("user_id", "=", employee.user_id.id),
                ("company_id", "=", employee.company_id.id),
            ])
            if duplicate:
                raise ValidationError(_("This user is already linked to another employee in this company."))

    @api.model_create_multi
    def create(self, vals_list):
        employees = super().create(vals_list)
        employees._sync_user_partner()
        if not self._sync_skip():
            employees._sync_to_hr_employee()
        return employees

    def write(self, vals):
        res = super().write(vals)
        if {"user_id", "work_email", "work_phone", "mobile_phone", "name"} & set(vals):
            self._sync_user_partner()
        if not self._sync_skip():
            self._sync_to_hr_employee()
        return res

    def _sync_user_partner(self):
        for employee in self.filtered("user_id"):
            partner = employee.user_id.partner_id
            partner_vals = {}
            if employee.work_email:
                partner_vals["email"] = employee.work_email
            if employee.work_phone:
                partner_vals["phone"] = employee.work_phone
            if employee.mobile_phone:
                partner_vals["mobile"] = employee.mobile_phone
            if employee.name and partner.name != employee.name:
                partner_vals["name"] = employee.name
            if partner_vals:
                partner.sudo().write(partner_vals)

    def action_archive(self):
        res = super().action_archive()
        self.filtered("user_id").write({"user_id": False})
        return res

    def action_link_current_user(self):
        """Link this employee profile to the logged-in user (for attendance systray)."""
        self.ensure_one()
        user = self.env.user
        if self.user_id and self.user_id != user:
            raise ValidationError(
                _("This employee is already linked to user %s.", self.user_id.login)
            )
        existing = self.search([
            ("user_id", "=", user.id),
            ("company_id", "=", self.company_id.id),
            ("id", "!=", self.id),
        ], limit=1)
        if existing:
            raise ValidationError(
                _("Your account is already linked to employee %s.", existing.name)
            )
        self.write({"user_id": user.id})
        return True
