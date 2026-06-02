def migrate(cr, version):
    """Re-sync employee avatars from hr.employee to smart.hr.employee."""
    cr.execute("SELECT 1 FROM ir_module_module WHERE name = 'hr' AND state = 'installed'")
    if not cr.fetchone():
        return
    from odoo import api, SUPERUSER_ID

    env = api.Environment(cr, SUPERUSER_ID, {})
    env["hr.employee"].search([])._ensure_smart_employee()
