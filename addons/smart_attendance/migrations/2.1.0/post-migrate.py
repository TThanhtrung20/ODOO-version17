def migrate(cr, version):
    from odoo import api, SUPERUSER_ID

    env = api.Environment(cr, SUPERUSER_ID, {})
    Holiday = env["smart.attendance.holiday"]
    for company in env["res.company"].search([]):
        config = env["smart.attendance.config"].get_config(company)
        if company == env.ref("base.main_company", raise_if_not_found=False):
            samples = [
                ("New Year", "01-01", "01-01"),
                ("Reunification Day", "04-30", "05-01"),
                ("National Day", "09-02", "09-02"),
            ]
            for name, start, end in samples:
                if Holiday.search([("config_id", "=", config.id), ("name", "=", name)], limit=1):
                    continue
                y = 2026
                Holiday.create({
                    "config_id": config.id,
                    "name": name,
                    "date_from": f"{y}-{start}",
                    "date_to": f"{y}-{end}",
                    "yearly": True,
                })
