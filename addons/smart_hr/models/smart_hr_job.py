from odoo import _, api, fields, models


class SmartHrJob(models.Model):
    _name = "smart.hr.job"
    _description = "Job Position"
    _inherit = ["mail.thread", "mail.activity.mixin", "smart.hr.sync.mixin"]
    _order = "sequence, name"

    name = fields.Char(required=True, translate=True)
    active = fields.Boolean(default=True)
    sequence = fields.Integer(default=10)
    description = fields.Html()
    department_id = fields.Many2one("smart.hr.department", string="Department")
    company_id = fields.Many2one("res.company", default=lambda self: self.env.company)
    employee_ids = fields.One2many("smart.hr.employee", "job_id", string="Employees")
    no_of_employee = fields.Integer(compute="_compute_employees", string="Current Employees", store=True)
    hr_job_id = fields.Many2one(
        "hr.job",
        string="Odoo HR Job",
        copy=False,
        index=True,
        groups="smart_hr.group_smart_hr_manager",
    )

    @api.model
    def _get_or_create_from_hr(self, hr_job):
        smart = self.search([("hr_job_id", "=", hr_job.id)], limit=1)
        if smart:
            return smart
        hr_job._ensure_smart_job()
        return self.search([("hr_job_id", "=", hr_job.id)], limit=1)

    def _sync_to_hr_job(self):
        if self._sync_skip() or "hr.job" not in self.env:
            return
        HrJob = self.env["hr.job"]
        for job in self:
            vals = {
                "name": job.name,
                "active": job.active,
                "company_id": job.company_id.id,
                "description": job.description or False,
            }
            if job.department_id and job.department_id.hr_department_id:
                vals["department_id"] = job.department_id.hr_department_id.id
            else:
                vals["department_id"] = False
            if job.hr_job_id:
                job.hr_job_id.with_context(smart_hr_sync_skip=True).write(vals)
            else:
                hr = HrJob.with_context(smart_hr_sync_skip=True).create(vals)
                job.with_context(smart_hr_sync_skip=True).write({"hr_job_id": hr.id})

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        if not self._sync_skip():
            records._sync_to_hr_job()
        return records

    def write(self, vals):
        res = super().write(vals)
        if not self._sync_skip():
            self._sync_to_hr_job()
        return res

    _sql_constraints = [
        (
            "name_company_uniq",
            "unique(name, company_id, department_id)",
            "The job position must be unique per department in a company.",
        ),
    ]

    @api.depends("employee_ids")
    def _compute_employees(self):
        data = self.env["smart.hr.employee"]._read_group(
            [("job_id", "in", self.ids), ("active", "=", True)],
            ["job_id"],
            ["__count"],
        )
        counts = {job.id: count for job, count in data}
        for job in self:
            job.no_of_employee = counts.get(job.id, 0)

    def copy(self, default=None):
        self.ensure_one()
        default = dict(default or {})
        if "name" not in default:
            default["name"] = _("%s (copy)", self.name)
        return super().copy(default)
