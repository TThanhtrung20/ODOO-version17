from odoo import _, fields, models
from odoo.exceptions import UserError


class SmartComponentBarcodeWizard(models.TransientModel):
    _name = "smart.component.barcode.wizard"
    _description = "Scan component barcodes for inbound / receipt"

    inbound_receipt_id = fields.Many2one(
        "smart.inbound.receipt",
        string="Inbound Receipt",
        readonly=True,
    )
    component_receipt_id = fields.Many2one(
        "smart.component.receipt",
        string="Component Receipt",
        readonly=True,
    )
    barcode = fields.Char(string="Barcode / Serial", required=True)
    last_message = fields.Text(string="Last result", readonly=True)

    def _resolve_scan(self, barcode):
        barcode = (barcode or "").strip()
        if not barcode:
            raise UserError(_("Barcode is empty."))

        Component = self.env["smart.component"]
        component = Component.search([("code", "=", barcode)], limit=1)
        if not component:
            component = Component.search([("name", "=", barcode)], limit=1)
        if component:
            return "component", component

        unit = self.env["smart.component.unit"].search([("unit_code", "=", barcode)], limit=1)
        if unit:
            return "unit", unit

        raise UserError(_('No component or unit code found for "%s".') % barcode)

    def _append_unit_to_inbound_line(self, receipt, component, unit_code):
        line = receipt.component_line_ids.filtered(
            lambda ln: ln.component_id == component
        )[:1]
        if line:
            existing = (line.unit_codes_text or "").strip()
            codes = [c.strip() for c in existing.splitlines() if c.strip()]
            if unit_code in codes:
                raise UserError(_("Unit code already on this receipt: %s") % unit_code)
            codes.append(unit_code)
            line.unit_codes_text = "\n".join(codes)
        else:
            self.env["smart.inbound.receipt.component.line"].create(
                {
                    "receipt_id": receipt.id,
                    "component_id": component.id,
                    "unit_codes_text": unit_code,
                }
            )

    def _add_component_qty_to_inbound(self, receipt, component, qty=1.0):
        line = receipt.component_line_ids.filtered(
            lambda ln: ln.component_id == component and not ln.use_unit_tracking
        )[:1]
        if line:
            line.quantity += qty
        else:
            self.env["smart.inbound.receipt.component.line"].create(
                {
                    "receipt_id": receipt.id,
                    "component_id": component.id,
                    "quantity": qty,
                }
            )

    def _process_inbound(self, receipt, kind, record):
        if kind == "unit":
            if record.state == "in_stock":
                raise UserError(
                    _("Unit %(code)s is already in stock.") % {"code": record.unit_code}
                )
            self._append_unit_to_inbound_line(receipt, record.component_id, record.unit_code)
            return _(
                "Added unit %(code)s for %(component)s.",
                code=record.unit_code,
                component=record.component_id.name,
            )
        if record.use_unit_tracking:
            raise UserError(
                _(
                    "Component %(name)s uses unit tracking. Scan unit serial codes instead.",
                    name=record.name,
                )
            )
        self._add_component_qty_to_inbound(receipt, record)
        return _("Added 1 × %(name)s to inbound components.", name=record.name)

    def _process_component_receipt(self, receipt, kind, record):
        if receipt.state != "draft":
            raise UserError(_("Only draft component receipts can be scanned."))
        if kind == "unit":
            if receipt.component_id and receipt.component_id != record.component_id:
                raise UserError(
                    _("This receipt is for %(exp)s, not %(got)s.")
                    % {
                        "exp": receipt.component_id.name,
                        "got": record.component_id.name,
                    }
                )
            if not receipt.component_id:
                receipt.component_id = record.component_id
            existing = (receipt.unit_codes_text or "").strip()
            codes = [c.strip() for c in existing.splitlines() if c.strip()]
            if record.unit_code in codes:
                raise UserError(_("Unit code already listed: %s") % record.unit_code)
            codes.append(record.unit_code)
            receipt.unit_codes_text = "\n".join(codes)
            return _("Added unit %(code)s.", code=record.unit_code)
        if receipt.component_id and receipt.component_id != record:
            raise UserError(
                _("This receipt is for %(exp)s, not %(got)s.")
                % {"exp": receipt.component_id.name, "got": record.name}
            )
        if not receipt.component_id:
            receipt.component_id = record
        if record.use_unit_tracking:
            raise UserError(_("Scan unit serial codes for %(name)s.") % {"name": record.name})
        receipt.quantity = (receipt.quantity or 0.0) + 1.0
        return _("Quantity now %(qty)s for %(name)s.", qty=receipt.quantity, name=record.name)

    def action_scan(self):
        self.ensure_one()
        if self.inbound_receipt_id:
            if self.inbound_receipt_id.state != "draft":
                raise UserError(_("Only draft inbound receipts can be scanned."))
            kind, record = self._resolve_scan(self.barcode)
            message = self._process_inbound(self.inbound_receipt_id, kind, record)
            return self.inbound_receipt_id._open_component_scan_wizard(message=message)
        if self.component_receipt_id:
            kind, record = self._resolve_scan(self.barcode)
            message = self._process_component_receipt(self.component_receipt_id, kind, record)
            return self.component_receipt_id._open_component_scan_wizard(message=message)
        raise UserError(_("No receipt linked to this scan session."))

    def action_done(self):
        return {"type": "ir.actions.act_window_close"}
