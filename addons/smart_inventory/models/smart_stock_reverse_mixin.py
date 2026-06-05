from odoo import _, fields, models
from odoo.exceptions import UserError


class SmartStockReverseMixin(models.AbstractModel):
    _name = "smart.stock.reverse.mixin"
    _description = "Reversal audit fields for confirmed stock documents"

    reversed_by_id = fields.Many2one(
        "res.users",
        string="Reversed By",
        readonly=True,
        copy=False,
    )
    reversed_at = fields.Datetime(string="Reversed At", readonly=True, copy=False)
    reverse_reason = fields.Text(
        string="Reversal Reason",
        copy=False,
        help="Required before reversing a confirmed document. Kept as audit trail.",
    )

    def _check_can_reverse_document(self):
        self.ensure_one()
        if not self.env.user.has_group("stock.group_stock_manager"):
            raise UserError(_("Only stock managers can reverse confirmed documents."))
        if not (self.reverse_reason or "").strip():
            raise UserError(_("Enter a reversal reason on the document before reversing."))

    def _reverse_stock_picking(self, picking):
        if not picking or picking.state != "done":
            return False
        ReturnWizard = self.env["stock.return.picking"]
        wizard = ReturnWizard.with_context(
            active_id=picking.id,
            active_ids=picking.ids,
            active_model="stock.picking",
        ).create({"picking_id": picking.id})
        new_picking_id, _pick_type_id = wizard._create_returns()
        return_pick = self.env["stock.picking"].browse(new_picking_id)
        return_pick.action_confirm()
        for move in return_pick.move_ids:
            move.quantity = move.product_uom_qty
        return_pick.button_validate()
        return return_pick
