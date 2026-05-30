from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class SmartComponentReceipt(models.Model):
    _name = "smart.component.receipt"
    _description = "Component Receipt"
    _order = "date desc, id desc"

    name = fields.Char(string="Reference", readonly=True, copy=False, default=lambda self: _("New"))
    state = fields.Selection(
        selection=[("draft", "Draft"), ("done", "Done")],
        string="Status",
        default="draft",
        required=True,
        readonly=True,
    )
    component_id = fields.Many2one(
        "smart.component",
        string="Component",
        required=True,
        ondelete="restrict",
        index=True,
    )
    use_unit_tracking = fields.Boolean(related="component_id.use_unit_tracking", readonly=True)
    warehouse_id = fields.Many2one(
        "stock.warehouse",
        string="Warehouse",
        required=True,
        check_company=True,
    )
    company_id = fields.Many2one(
        "res.company",
        related="warehouse_id.company_id",
        store=True,
        readonly=True,
    )
    date = fields.Datetime(string="Receipt Date", default=fields.Datetime.now, required=True)
    quantity = fields.Float(
        string="Quantity",
        default=1.0,
        help="Bulk quantity received (when not using unit codes).",
    )
    unit_codes_text = fields.Text(
        string="Unit Codes",
        help="One unit code per line (for components tracked by unit code).",
    )
    unit_ids = fields.Many2many(
        "smart.component.unit",
        string="Units Received",
        readonly=True,
        copy=False,
    )
    qty_on_hand_after = fields.Float(string="Stock After", readonly=True, copy=False)
    origin = fields.Char(
        string="Source Document",
        help="Purchase order, supplier delivery note, etc.",
    )
    note = fields.Text(string="Notes")
    user_id = fields.Many2one(
        "res.users",
        string="Received By",
        default=lambda self: self.env.user,
        readonly=True,
    )
    inbound_receipt_id = fields.Many2one(
        "smart.inbound.receipt",
        string="Unified Inbound Receipt",
        ondelete="set null",
        copy=False,
        index=True,
    )

    @api.onchange("component_id")
    def _onchange_component_id(self):
        if self.component_id and self.component_id.warehouse_id:
            self.warehouse_id = self.component_id.warehouse_id

    @api.model_create_multi
    def create(self, vals_list):
        seq = self.env["ir.sequence"]
        for vals in vals_list:
            if vals.get("name", _("New")) == _("New"):
                vals["name"] = seq.next_by_code("smart.component.receipt") or _("New")
        receipts = super().create(vals_list)
        receipts.mapped("component_id")._invalidate_stock_overview()
        return receipts

    def write(self, vals):
        components = self.mapped("component_id")
        res = super().write(vals)
        (components | self.mapped("component_id"))._invalidate_stock_overview()
        return res

    def unlink(self):
        components = self.mapped("component_id")
        res = super().unlink()
        components._invalidate_stock_overview()
        return res

    def _parse_unit_codes(self):
        self.ensure_one()
        codes = []
        seen = set()
        for line in (self.unit_codes_text or "").splitlines():
            code = line.strip()
            if not code:
                continue
            if code in seen:
                raise ValidationError(_("Duplicate unit code in list: %s") % code)
            seen.add(code)
            codes.append(code)
        return codes

    def action_receive(self):
        for receipt in self.filtered(lambda r: r.state == "draft"):
            units = receipt.component_id.receive_stock(
                quantity=receipt.quantity,
                unit_codes=receipt._parse_unit_codes() if receipt.use_unit_tracking else None,
                warehouse=receipt.warehouse_id,
                origin=receipt.origin,
            )
            receipt.write(
                {
                    "state": "done",
                    "unit_ids": [(6, 0, units.ids)] if units else False,
                    "qty_on_hand_after": receipt.component_id._available_qty(),
                }
            )
        return True

