from markupsafe import Markup

from odoo import _, api, fields, models


class StockPicking(models.Model):
    _inherit = "stock.picking"

    smart_inbound_receipt_id = fields.Many2one(
        "smart.inbound.receipt",
        string="Unified Inbound Receipt",
        copy=False,
        index=True,
    )

    @api.model
    def _smart_empty_list_help_markup(self, picking_type_code):
        """HTML help for empty picking lists (must be Markup for the web client)."""
        messages = {
            "incoming": (
                _("No receipts to process yet."),
                _("Create a receipt from a purchase order or register goods when they arrive."),
            ),
            "outgoing": (
                _("No delivery orders to process."),
                _("Ready delivery orders will appear here."),
            ),
        }
        top, bottom = messages.get(
            picking_type_code,
            (
                _("No transfers to process."),
                _("Use internal transfers to move stock between locations."),
            ),
        )
        return Markup(
            '<p class="o_view_nocontent_smiling_face o_view_nocontent_stock">%s</p>'
            '<p class="text-muted">%s</p>'
        ) % (top, bottom)

    @api.model
    def get_empty_list_help(self, help_message):
        code = self._context.get("restricted_picking_type_code") or self.picking_type_code
        return self._smart_empty_list_help_markup(code)
