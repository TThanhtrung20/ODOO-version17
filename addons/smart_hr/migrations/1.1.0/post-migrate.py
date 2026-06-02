def migrate(cr, version):
    """Import existing hr.* records into smart.hr.* on upgrade."""
    cr.execute("SELECT 1 FROM ir_module_module WHERE name = 'hr' AND state = 'installed'")
    if not cr.fetchone():
        return
    from odoo import api, SUPERUSER_ID

    env = api.Environment(cr, SUPERUSER_ID, {})
    env["hr.department"].search([])._ensure_smart_department()
    env["hr.job"].search([])._ensure_smart_job()
    env["hr.employee"].search([])._ensure_smart_employee()
