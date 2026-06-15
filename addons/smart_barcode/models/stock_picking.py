from odoo import _, api, fields, models
from odoo.exceptions import UserError

from odoo.addons.smart_inventory.models.product_compat import product_is_storable


class StockPicking(models.Model):
    _inherit = "stock.picking"

    smart_last_scan_message = fields.Char(
        string="Last Scan",
        readonly=True,
        copy=False,
    )
    scanned_document = fields.Binary(
        string="Scanned Document",
        attachment=True,
        copy=False,
    )
    scanned_fname = fields.Char(
        string="Document Filename",
        copy=False,
    )

    def action_smart_barcode_scan_wizard(self):
        self.ensure_one()
        if self.state in ("done", "cancel"):
            raise UserError(_("You cannot scan barcodes on a completed or cancelled transfer."))
        return self._smart_open_scan_wizard()

    def _smart_open_scan_wizard(self, message=None):
        self.ensure_one()
        if message:
            self.smart_last_scan_message = message
        return {
            "type": "ir.actions.act_window",
            "name": _("Scan Barcode"),
            "res_model": "smart.barcode.scan.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_picking_id": self.id,
                "default_last_message": message or self.smart_last_scan_message or "",
            },
        }

    def _smart_resolve_barcode(self, barcode):
        """Return ('product', record) or ('component_unit', record) or raise."""
        barcode = (barcode or "").strip()
        if not barcode:
            raise UserError(_("Barcode is empty."))

        Product = self.env["product.product"]
        product = Product.search([("barcode", "=", barcode)], limit=1)
        if not product:
            product = Product.search([("default_code", "=", barcode)], limit=1)
        if not product:
            product = Product.search([("name", "=", barcode)], limit=1)
        if not product:
            products = Product.search([("name", "ilike", barcode)], limit=2)
            if len(products) == 1:
                product = products
        if product:
            return "product", product

        if "smart.component.unit" in self.env:
            unit = self.env["smart.component.unit"].search([("unit_code", "=", barcode)], limit=1)
            if unit:
                return "component_unit", unit

        raise UserError(_('No product or component unit found for "%s".') % barcode)

    def _smart_add_product_move(self, product, qty=1.0):
        self.ensure_one()
        if not product_is_storable(product):
            raise UserError(
                _("Product %(name)s is not storable. Enable inventory tracking on the product.")
                % {"name": product.display_name}
            )

        Move = self.env["stock.move"]
        existing = Move.search(
            [
                ("picking_id", "=", self.id),
                ("product_id", "=", product.id),
                ("state", "not in", ("done", "cancel")),
            ],
            limit=1,
        )
        if existing:
            existing.product_uom_qty += qty
            total = existing.product_uom_qty
        else:
            Move.create(
                {
                    "name": product.display_name,
                    "product_id": product.id,
                    "product_uom_qty": qty,
                    "product_uom": product.uom_id.id,
                    "picking_id": self.id,
                    "location_id": self.location_id.id,
                    "location_dest_id": self.location_dest_id.id,
                    "company_id": self.company_id.id,
                }
            )
            total = qty

        return _("Added %(qty)s × %(product)s (total on transfer: %(total)s)") % {
            "qty": qty,
            "product": product.display_name,
            "total": total,
        }

    def smart_process_barcode(self, barcode, qty=1.0):
        """Process one scan; returns user message."""
        self.ensure_one()
        if self.state in ("done", "cancel"):
            raise UserError(_("You cannot scan barcodes on a completed or cancelled transfer."))

        kind, record = self._smart_resolve_barcode(barcode)
        if kind == "product":
            return self._smart_add_product_move(record, qty=qty)
        unit = record
        state_label = dict(unit._fields["state"].selection).get(unit.state, unit.state)
        return _(
            "Component unit %(serial)s — %(component)s (%(state)s). "
            "Component stock is managed in Smart Inventory, not on this transfer."
        ) % {
            "serial": unit.unit_code,
            "component": unit.component_id.display_name,
            "state": state_label,
        }
