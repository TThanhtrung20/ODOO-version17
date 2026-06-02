def migrate(cr, version):
    """Point attendance rows to hr.employee before the Many2one comodel changes."""
    from odoo import api, SUPERUSER_ID

    env = api.Environment(cr, SUPERUSER_ID, {})
    if "smart.hr.employee" not in env:
        return

    cr.execute(
        """
        ALTER TABLE smart_hr_attendance
        DROP CONSTRAINT IF EXISTS smart_hr_attendance_employee_id_fkey
        """
    )
    cr.execute(
        """
        ALTER TABLE smart_hr_attendance
        DROP CONSTRAINT IF EXISTS smart_hr_attendance_department_id_fkey
        """
    )
    cr.execute("UPDATE smart_hr_attendance SET department_id = NULL")

    SmartEmployee = env["smart.hr.employee"]
    HrEmployee = env["hr.employee"]
    for smart in SmartEmployee.search([]):
        hr = smart.hr_employee_id
        if not hr and smart.user_id:
            hr = HrEmployee.search(
                [("user_id", "=", smart.user_id.id), ("company_id", "=", smart.company_id.id)],
                limit=1,
            )
        if not hr:
            hr = HrEmployee.create({
                "name": smart.name,
                "user_id": smart.user_id.id if smart.user_id else False,
                "company_id": smart.company_id.id,
                "work_email": smart.work_email or False,
            })
            smart.with_context(smart_hr_sync_skip=True).write({"hr_employee_id": hr.id})
        cr.execute(
            "UPDATE smart_hr_attendance SET employee_id = %s WHERE employee_id = %s",
            (hr.id, smart.id),
        )
