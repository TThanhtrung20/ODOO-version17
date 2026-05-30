from odoo.addons.smart_inventory.hooks import _restore_overview_action_id


def migrate(cr, version):
    from odoo import api, SUPERUSER_ID

    env = api.Environment(cr, SUPERUSER_ID, {})
    _restore_overview_action_id(env)
