def migrate(cr, version):
    """Refresh stored department and optionally remove deprecated Smart HR."""
    from odoo import api, SUPERUSER_ID

    env = api.Environment(cr, SUPERUSER_ID, {})
    obsolete_views = env["ir.ui.view"].search([
        ("model", "=", "hr.employee"),
        "|",
        ("name", "ilike", "smart.attendance"),
        ("arch_db", "ilike", "smart_employee_id"),
    ])
    obsolete_views.unlink()

    cr.execute(
        """
        UPDATE smart_hr_attendance AS a
        SET department_id = e.department_id
        FROM hr_employee AS e
        WHERE a.employee_id = e.id
        """
    )

    module = env["ir.module.module"].search([
        ("name", "=", "smart_hr"),
        ("state", "=", "installed"),
    ], limit=1)
    if module:
        module.button_uninstall()
