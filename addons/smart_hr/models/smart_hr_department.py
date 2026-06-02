from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SmartHrDepartment(models.Model):
    _name = "smart.hr.department"
    _description = "Department"
    _inherit = ["mail.thread", "mail.activity.mixin", "smart.hr.sync.mixin"]
    _order = "name"
    _rec_name = "complete_name"
    _parent_store = True

    name = fields.Char(required=True, translate=True)
    complete_name = fields.Char(compute="_compute_complete_name", store=True, recursive=True)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one(
        "res.company",
        default=lambda self: self.env.company,
        index=True,
    )
    parent_id = fields.Many2one("smart.hr.department", string="Parent Department", index=True)
    child_ids = fields.One2many("smart.hr.department", "parent_id", string="Child Departments")
    manager_id = fields.Many2one("smart.hr.employee", string="Manager", tracking=True)
    member_ids = fields.One2many("smart.hr.employee", "department_id", string="Members", readonly=True)
    total_employee = fields.Integer(compute="_compute_total_employee", string="Total Employees")
    parent_path = fields.Char(index=True)
    note = fields.Text()
    hr_department_id = fields.Many2one(
        "hr.department",
        string="Odoo HR Department",
        copy=False,
        index=True,
        groups="smart_hr.group_smart_hr_manager",
    )

    @api.model
    def _get_or_create_from_hr(self, hr_department):
        smart = self.search([("hr_department_id", "=", hr_department.id)], limit=1)
        if smart:
            return smart
        hr_department._ensure_smart_department()
        return self.search([("hr_department_id", "=", hr_department.id)], limit=1)

    def _sync_to_hr_department(self):
        if self._sync_skip() or "hr.department" not in self.env:
            return
        HrDept = self.env["hr.department"]
        for dept in self:
            vals = {
                "name": dept.name,
                "active": dept.active,
                "company_id": dept.company_id.id,
                "note": dept.note or False,
            }
            if dept.parent_id and dept.parent_id.hr_department_id:
                vals["parent_id"] = dept.parent_id.hr_department_id.id
            elif not dept.parent_id:
                vals["parent_id"] = False
            if dept.hr_department_id:
                dept.hr_department_id.with_context(smart_hr_sync_skip=True).write(vals)
            else:
                hr = HrDept.with_context(smart_hr_sync_skip=True).create(vals)
                dept.with_context(smart_hr_sync_skip=True).write({"hr_department_id": hr.id})

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        if not self._sync_skip():
            records._sync_to_hr_department()
        return records

    def write(self, vals):
        res = super().write(vals)
        if not self._sync_skip():
            self._sync_to_hr_department()
        return res

    @api.depends("name", "parent_id.complete_name")
    def _compute_complete_name(self):
        for department in self:
            if department.parent_id:
                department.complete_name = "%s / %s" % (department.parent_id.complete_name, department.name)
            else:
                department.complete_name = department.name

    @api.depends("member_ids")
    def _compute_total_employee(self):
        data = self.env["smart.hr.employee"]._read_group(
            [("department_id", "in", self.ids)],
            ["department_id"],
            ["__count"],
        )
        counts = {department.id: count for department, count in data}
        for department in self:
            department.total_employee = counts.get(department.id, 0)

    @api.constrains("parent_id")
    def _check_parent_id(self):
        if not self._check_recursion():
            raise ValidationError(_("You cannot create recursive departments."))
