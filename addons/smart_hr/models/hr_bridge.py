from odoo import api, fields, models

from .hr_sync_mixin import SYNC_DEPARTMENT_FIELDS, SYNC_JOB_FIELDS


def _sync_skip(env):
    return bool(env.context.get("smart_hr_sync_skip"))


class HrDepartment(models.Model):
    _inherit = "hr.department"

    smart_department_ids = fields.One2many(
        "smart.hr.department",
        "hr_department_id",
        string="Smart Departments",
    )

    def _ensure_smart_department(self):
        Department = self.env["smart.hr.department"]
        smart_departments = Department
        for hr_dept in self:
            smart = Department.search([("hr_department_id", "=", hr_dept.id)], limit=1)
            if not smart:
                parent_smart = (
                    hr_dept.parent_id._ensure_smart_department()[:1]
                    if hr_dept.parent_id
                    else Department
                )
                smart = Department.with_context(smart_hr_sync_skip=True).create({
                    "name": hr_dept.name,
                    "active": hr_dept.active,
                    "company_id": hr_dept.company_id.id,
                    "note": hr_dept.note or False,
                    "hr_department_id": hr_dept.id,
                    "parent_id": parent_smart.id if parent_smart else False,
                })
            smart_departments |= smart
        return smart_departments

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        if not _sync_skip(self.env):
            records._ensure_smart_department()
        return records

    def write(self, vals):
        res = super().write(vals)
        if _sync_skip(self.env):
            return res
        sync_fields = set(SYNC_DEPARTMENT_FIELDS) | {"parent_id"}
        if sync_fields & set(vals):
            for hr_dept in self:
                smart = self.env["smart.hr.department"].search(
                    [("hr_department_id", "=", hr_dept.id)], limit=1
                )
                if not smart:
                    hr_dept._ensure_smart_department()
                    continue
                smart_vals = {
                    f: hr_dept[f] for f in SYNC_DEPARTMENT_FIELDS if f in vals or f in self._fields
                }
                if "parent_id" in vals:
                    parent_smart = (
                        hr_dept.parent_id._ensure_smart_department()[:1]
                        if hr_dept.parent_id
                        else self.env["smart.hr.department"]
                    )
                    smart_vals["parent_id"] = parent_smart.id if parent_smart else False
                smart.with_context(smart_hr_sync_skip=True).write(smart_vals)
        return res


class HrJob(models.Model):
    _inherit = "hr.job"

    smart_job_ids = fields.One2many("smart.hr.job", "hr_job_id", string="Smart Jobs")

    def _ensure_smart_job(self):
        Job = self.env["smart.hr.job"]
        for hr_job in self:
            if Job.search([("hr_job_id", "=", hr_job.id)], limit=1):
                continue
            dept_smart = False
            if hr_job.department_id:
                hr_job.department_id._ensure_smart_department()
                dept_smart = self.env["smart.hr.department"].search(
                    [("hr_department_id", "=", hr_job.department_id.id)], limit=1
                )
            Job.with_context(smart_hr_sync_skip=True).create({
                "name": hr_job.name,
                "active": hr_job.active,
                "company_id": hr_job.company_id.id,
                "description": hr_job.description or False,
                "hr_job_id": hr_job.id,
                "department_id": dept_smart.id if dept_smart else False,
            })

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        if not _sync_skip(self.env):
            records._ensure_smart_job()
        return records

    def write(self, vals):
        res = super().write(vals)
        if _sync_skip(self.env):
            return res
        sync_fields = set(SYNC_JOB_FIELDS) | {"department_id"}
        if sync_fields & set(vals):
            for hr_job in self:
                smart = self.env["smart.hr.job"].search([("hr_job_id", "=", hr_job.id)], limit=1)
                if not smart:
                    hr_job._ensure_smart_job()
                    continue
                smart_vals = {f: hr_job[f] for f in SYNC_JOB_FIELDS if f in vals}
                if "department_id" in vals:
                    if hr_job.department_id:
                        hr_job.department_id._ensure_smart_department()
                        dept = self.env["smart.hr.department"].search(
                            [("hr_department_id", "=", hr_job.department_id.id)], limit=1
                        )
                        smart_vals["department_id"] = dept.id if dept else False
                    else:
                        smart_vals["department_id"] = False
                smart.with_context(smart_hr_sync_skip=True).write(smart_vals)
        return res


class HrEmployee(models.Model):
    _inherit = "hr.employee"

    smart_employee_ids = fields.One2many(
        "smart.hr.employee",
        "hr_employee_id",
        string="Smart Employees",
    )
    smart_employee_id = fields.Many2one(
        "smart.hr.employee",
        string="Smart HR Employee",
        compute="_compute_smart_employee_id",
        store=True,
        help="Linked record used by Smart Attendance (synced from this employee).",
    )

    @api.depends("smart_employee_ids")
    def _compute_smart_employee_id(self):
        for hr_emp in self:
            hr_emp.smart_employee_id = hr_emp.smart_employee_ids[:1].id if hr_emp.smart_employee_ids else False

    def _ensure_smart_employee(self):
        Employee = self.env["smart.hr.employee"]
        mixin = self.env["smart.hr.sync.mixin"]
        for hr_emp in self:
            smart = Employee.search([("hr_employee_id", "=", hr_emp.id)], limit=1)
            if not smart and hr_emp.user_id:
                smart = Employee.search([
                    ("user_id", "=", hr_emp.user_id.id),
                    ("company_id", "=", hr_emp.company_id.id),
                ], limit=1)
            vals = mixin._sync_vals_employee_hr_to_smart(hr_emp)
            vals["hr_employee_id"] = hr_emp.id
            if smart:
                smart.with_context(smart_hr_sync_skip=True).write(vals)
            else:
                Employee.with_context(smart_hr_sync_skip=True).create(vals)

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        if not _sync_skip(self.env):
            records._ensure_smart_employee()
        return records

    def write(self, vals):
        res = super().write(vals)
        if _sync_skip(self.env):
            return res
        from .hr_sync_mixin import SYNC_EMPLOYEE_FIELDS, SYNC_EMPLOYEE_IMAGE_FIELD

        if (
            set(SYNC_EMPLOYEE_FIELDS) & set(vals)
            or {SYNC_EMPLOYEE_IMAGE_FIELD, "department_id", "job_id"} & set(vals)
        ):
            self._ensure_smart_employee()
        return res
