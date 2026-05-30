import logging

_logger = logging.getLogger(__name__)


def post_init_hook(env):
    """Keep overview action at id 536 when upgrading from act_window to client action."""
    _restore_overview_action_id(env)


def _restore_overview_action_id(env):
    Actions = env["ir.actions.actions"].sudo()
    if Actions.browse(536).exists():
        return

    overview = env.ref("smart_inventory.action_smart_overview", raise_if_not_found=False)
    if not overview or overview.id == 536:
        return

    old_id = overview.id
    env.cr.execute(
        """
        UPDATE ir_act_client SET id = 536 WHERE id = %s;
        UPDATE ir_actions SET id = 536 WHERE id = %s;
        UPDATE ir_ui_menu SET action = 'ir.actions.client,536'
            WHERE action = %s;
        UPDATE ir_model_data SET res_id = 536
            WHERE module = 'smart_inventory' AND name = 'action_smart_overview';
        SELECT setval(
            pg_get_serial_sequence('ir_actions', 'id'),
            (SELECT COALESCE(MAX(id), 1) FROM ir_actions)
        );
        """,
        (old_id, old_id, f"ir.actions.client,{old_id}"),
    )
    env.registry.clear_cache()
    _logger.info(
        "smart_inventory: restored overview client action id %s -> 536",
        old_id,
    )
