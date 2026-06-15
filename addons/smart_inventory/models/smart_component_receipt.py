from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
import base64
from io import BytesIO

try:
    from ..utils import ocr_utils
except Exception:
    try:
        from addons.smart_inventory.utils import ocr_utils
    except Exception:
        ocr_utils = None


def _safe_import_pytesseract():
    try:
        import pytesseract
        from PIL import Image

        return pytesseract, Image
    except Exception:
        return None, None


def _safe_import_pdf2image():
    try:
        from pdf2image import convert_from_bytes

        return convert_from_bytes
    except Exception:
        return None


class SmartComponentReceipt(models.Model):
    _name = "smart.component.receipt"
    _inherit = ["smart.warehouse.mixin"]
    _description = "Component Receipt"
    _order = "date desc, id desc"

    name = fields.Char(string="Receipt Reference", required=True, default=lambda self: _("New"))
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("done", "Done"),
            ("cancel", "Cancelled"),
        ],
        string="Status",
        default="draft",
        readonly=True,
        copy=False,
    )
    reversed_by_id = fields.Many2one(
        "res.users",
        string="Reversed By",
        readonly=True,
        copy=False,
    )
    reversed_at = fields.Datetime(string="Reversed At", readonly=True, copy=False)
    reverse_reason = fields.Text(string="Reversal Reason", copy=False)
    component_id = fields.Many2one(
        "smart.component",
        string="Component",
        required=True,
        ondelete="restrict",
        index=True,
    )
    use_unit_tracking = fields.Boolean(
        related="component_id.use_unit_tracking",
        readonly=True,
    )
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
    scanned_document = fields.Binary(string="Scanned Document", attachment=True)
    scanned_fname = fields.Char(string="Document Filename")
    scanned_preview = fields.Binary(string="Document Preview", attachment=True)
    scanned_preview_fname = fields.Char(string="Preview Filename")
    ocr_text = fields.Text(string="OCR Text", readonly=True)
    ocr_vendor = fields.Char(string="OCR: Vendor", readonly=True)
    ocr_date = fields.Char(string="OCR: Date", readonly=True)
    ocr_date_dt = fields.Date(string="OCR: Date (parsed)", readonly=True)
    ocr_total = fields.Char(string="OCR: Total", readonly=True)
    ocr_total_amount = fields.Float(string="OCR: Total (parsed)", readonly=True)
    ocr_partner_id = fields.Many2one(
        "res.partner",
        string="OCR: Vendor (partner)",
        readonly=True,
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

    def _check_can_reverse(self):
        self.ensure_one()
        if self.state != "done":
            raise UserError(_("Only confirmed component receipts can be reversed."))
        if not self.env.user.has_group("stock.group_stock_manager"):
            raise UserError(_("Only stock managers can reverse confirmed receipts."))
        if not (self.reverse_reason or "").strip():
            raise UserError(_("Enter a reversal reason before reversing."))

    def action_reverse(self):
        for receipt in self:
            receipt._check_can_reverse()
            component = receipt.component_id
            if receipt.use_unit_tracking:
                used = receipt.unit_ids.filtered(lambda u: u.state != "in_stock")
                if used:
                    codes = ", ".join(used.mapped("unit_code"))
                    raise UserError(
                        _("Cannot reverse: unit(s) already issued: %s") % codes
                    )
                receipt.unit_ids.unlink()
            else:
                if component.qty_on_hand < receipt.quantity:
                    raise UserError(
                        _(
                            "Cannot reverse %(name)s: not enough stock "
                            "(on hand %(qty)s, receipt %(need)s)."
                        )
                        % {
                            "name": component.name,
                            "qty": component.qty_on_hand,
                            "need": receipt.quantity,
                        }
                    )
                component.qty_on_hand -= receipt.quantity
            component._invalidate_stock_overview()
            receipt.write(
                {
                    "state": "cancel",
                    "reversed_by_id": self.env.user.id,
                    "reversed_at": fields.Datetime.now(),
                }
            )
        return True

    def action_run_ocr(self):
        """Run OCR on the attached scanned document (requires tesseract + pytesseract).

        This is a lightweight parser that fills `ocr_text` and attempts to extract
        vendor, date and total amount using simple heuristics.
        """
        pytesseract, Image = _safe_import_pytesseract()
        if not pytesseract:
            raise UserError(
                _(
                    "OCR unavailable: install Tesseract engine and Python packages 'pytesseract' and 'Pillow'."
                )
            )

        convert_from_bytes = _safe_import_pdf2image()

        for rec in self:
            if not rec.scanned_document:
                raise UserError(_("No scanned document attached."))

            try:
                data = base64.b64decode(rec.scanned_document)

                images = None
                # If PDF, try to convert to images
                if rec.scanned_fname and rec.scanned_fname.lower().endswith('.pdf') and convert_from_bytes:
                    try:
                        images = convert_from_bytes(data, dpi=200)
                    except Exception:
                        images = None

                if images and len(images) > 0:
                    # Use first page as preview
                    buf = BytesIO()
                    # resize preview to reasonable size
                    preview_img = images[0]
                    try:
                        preview_img.thumbnail((1200, 1200), Image.ANTIALIAS)
                    except Exception:
                        pass
                    preview_img.save(buf, format='JPEG')
                    preview_b = base64.b64encode(buf.getvalue()).decode('utf-8')
                    rec.scanned_preview = preview_b
                    rec.scanned_preview_fname = 'preview.jpg'

                    # run OCR on all pages and concatenate
                    texts = []
                    for img in images:
                        texts.append(pytesseract.image_to_string(img, lang='eng+vie'))
                    text = '\n\n'.join(texts)
                else:
                    # treat as image
                    img = Image.open(BytesIO(data))
                    # store preview
                    buf = BytesIO()
                    try:
                        img.thumbnail((1200, 1200), Image.ANTIALIAS)
                    except Exception:
                        pass
                    img.save(buf, format='JPEG')
                    rec.scanned_preview = base64.b64encode(buf.getvalue()).decode('utf-8')
                    rec.scanned_preview_fname = 'preview.jpg'
                    text = pytesseract.image_to_string(img, lang='eng+vie')
                rec.ocr_text = text

                # Use shared parsing utilities when available
                parsed = None
                if ocr_utils:
                    try:
                        parsed = ocr_utils.parse_ocr_text(text)
                    except Exception:
                        parsed = None

                if parsed:
                    rec.ocr_vendor = parsed.get('vendor') or False
                    rec.ocr_date = parsed.get('date') or False
                    rec.ocr_date_dt = parsed.get('date') or False
                    rec.ocr_total = str(parsed.get('total')) if parsed.get('total') is not None else False
                    rec.ocr_total_amount = parsed.get('total') or 0.0

                    # Map vendor string to a res.partner when possible
                    try:
                        vendor_name = parsed.get('vendor')
                        if vendor_name:
                            partner = self.env['res.partner'].search([('name', 'ilike', vendor_name)], limit=1)
                            if partner:
                                rec.ocr_partner_id = partner.id
                            else:
                                # create a minimal partner record
                                partner = self.env['res.partner'].create({'name': vendor_name})
                                rec.ocr_partner_id = partner.id
                        # Auto-fill origin with vendor if empty
                        if vendor_name and not (rec.origin or '').strip():
                            rec.origin = vendor_name
                        # Auto-fill date when parsed and record date is not set
                        parsed_date = parsed.get('date')
                        if parsed_date and not rec.date:
                            # parsed_date is ISO 'YYYY-MM-DD'
                            try:
                                rec.date = parsed_date + ' 00:00:00'
                                rec.ocr_date_dt = parsed_date
                            except Exception:
                                pass
                    except Exception:
                        rec.ocr_partner_id = False
                else:
                    # fallback to previous heuristics
                    import re

                    date_match = re.search(r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})", text)
                    if not date_match:
                        date_match = re.search(r"(\d{4}[/-]\d{1,2}[/-]\d{1,2})", text)
                    rec.ocr_date = date_match.group(1) if date_match else False

                    total_match = None
                    for line in text.splitlines():
                        if re.search(r"(total|tổng|amount|sum|than h|thanhtien|tien)", line, re.IGNORECASE):
                            m = re.search(r"([\d.,]+)\s*(vnd|đ|vnđ)?", line.replace(' ', ''))
                            if m:
                                total_match = m.group(1)
                                break
                    if not total_match:
                        nums = re.findall(r"[\d]{1,3}(?:[\.,][\d]{3})*(?:[\.,][\d]{1,2})?", text)
                        if nums:
                            total_match = nums[-1]
                    rec.ocr_total = total_match or False

                    vendor = None
                    for line in text.splitlines():
                        if re.search(r"(supplier|vendor|nhà cung cấp|ncc|người bán|bên bán|nhacungcap)", line, re.IGNORECASE):
                            parts = re.split(r"[:\-]\s*", line, maxsplit=1)
                            vendor = parts[1].strip() if len(parts) > 1 else line.strip()
                            break
                    rec.ocr_vendor = vendor or False

            except Exception as e:
                raise UserError(_(f"OCR failed: {e}"))

        return True

