from odoo import api, models

# Fields kept aligned between hr.* and smart.hr.* records
SYNC_EMPLOYEE_FIELDS = (
    "name",
    "work_email",
    "work_phone",
    "mobile_phone",
    "user_id",
    "active",
    "company_id",
    "barcode",
    "job_title",
)
SYNC_EMPLOYEE_IMAGE_FIELD = "image_1920"
SYNC_DEPARTMENT_FIELDS = ("name", "active", "company_id", "note")
SYNC_JOB_FIELDS = ("name", "active", "company_id", "description")


class SmartHrSyncMixin(models.AbstractModel):
    _name = "smart.hr.sync.mixin"
    _description = "HR ↔ Smart HR sync helpers"

    @api.model
    def _sync_skip(self):
        return bool(self.env.context.get("smart_hr_sync_skip"))

    @api.model
    def _m2o_id(self, record, field_name):
        value = record[field_name]
        return value.id if value else False

    @api.model
    def _employee_image_vals(self, record):
        if SYNC_EMPLOYEE_IMAGE_FIELD not in record._fields:
            return {}
        return {SYNC_EMPLOYEE_IMAGE_FIELD: record[SYNC_EMPLOYEE_IMAGE_FIELD] or False}

    @api.model
    def _sync_vals_employee_hr_to_smart(self, hr_employee):
        vals = {
            "name": hr_employee.name,
            "work_email": hr_employee.work_email,
            "work_phone": hr_employee.work_phone,
            "mobile_phone": hr_employee.mobile_phone,
            "user_id": self._m2o_id(hr_employee, "user_id"),
            "active": hr_employee.active,
            "company_id": self._m2o_id(hr_employee, "company_id"),
            "barcode": hr_employee.barcode,
            "job_title": hr_employee.job_title or False,
        }
        if hr_employee.department_id:
            vals["department_id"] = self.env["smart.hr.department"]._get_or_create_from_hr(
                hr_employee.department_id
            ).id
        else:
            vals["department_id"] = False
        if hr_employee.job_id:
            vals["job_id"] = self.env["smart.hr.job"]._get_or_create_from_hr(hr_employee.job_id).id
        else:
            vals["job_id"] = False
        vals.update(self._employee_image_vals(hr_employee))
        return vals

    @api.model
    def _sync_vals_employee_smart_to_hr(self, smart_employee):
        vals = {
            "name": smart_employee.name,
            "work_email": smart_employee.work_email,
            "work_phone": smart_employee.work_phone,
            "mobile_phone": smart_employee.mobile_phone,
            "user_id": self._m2o_id(smart_employee, "user_id"),
            "active": smart_employee.active,
            "company_id": self._m2o_id(smart_employee, "company_id"),
            "barcode": smart_employee.barcode,
            "job_title": smart_employee.job_title or False,
        }
        if smart_employee.department_id and smart_employee.department_id.hr_department_id:
            vals["department_id"] = smart_employee.department_id.hr_department_id.id
        else:
            vals["department_id"] = False
        if smart_employee.job_id and smart_employee.job_id.hr_job_id:
            vals["job_id"] = smart_employee.job_id.hr_job_id.id
        else:
            vals["job_id"] = False
        vals.update(self._employee_image_vals(smart_employee))
        return vals
