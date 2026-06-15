from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

from .product_compat import product_is_storable, product_storable_domain


class SmartInboundReceipt(models.Model):
    _name = "smart.inbound.receipt"
    _inherit = ["smart.stock.reverse.mixin"]
    _description = "Unified Inbound Receipt"
    _order = "scheduled_date desc, id desc"

    name = fields.Char(string="Reference", readonly=True, copy=False, default=lambda self: _("New"))
    state = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("done", "Done"),
            ("cancel", "Cancelled"),
        ],
        string="Status",
        default="draft",
        required=True,
        copy=False,
    )
    partner_id = fields.Many2one(
        "res.partner",
        string="Receive From",
        check_company=True,
    )
    partner_ref = fields.Char(
        string="Vendor Reference",
        help="Supplier delivery note or vendor document number.",
    )
    purchase_order_id = fields.Many2one(
        "purchase.order",
        string="Purchase Order",
        check_company=True,
        domain="[('state', 'in', ('purchase', 'done'))]",
    )
    warehouse_id = fields.Many2one(
        "stock.warehouse",
        string="Warehouse",
        required=True,
        check_company=True,
    )
    picking_type_id = fields.Many2one(
        "stock.picking.type",
        string="Operation Type",
        required=True,
        check_company=True,
        domain="[('code', '=', 'incoming'), ('warehouse_id', '=', warehouse_id)]",
    )
    scheduled_date = fields.Datetime(
        string="Scheduled Date",
        default=fields.Datetime.now,
        required=True,
    )
    date_done = fields.Datetime(string="Done Date", readonly=True, copy=False)
    origin = fields.Char(
        string="Source Document",
        help="Purchase request, PO, delivery note, or other reference.",
    )
    location_id = fields.Many2one(
        "stock.location",
        string="Source Location",
        check_company=True,
        domain="[('usage', '=', 'supplier')]",
    )
    location_dest_id = fields.Many2one(
        "stock.location",
        string="Destination Location",
        check_company=True,
        domain="[('usage', '=', 'internal')]",
    )
    user_id = fields.Many2one(
        "res.users",
        string="Responsible",
        default=lambda self: self.env.user,
        check_company=True,
    )
    picking_name = fields.Char(
        string="Stock Receipt No.",
        related="picking_id.name",
        readonly=True,
    )
    note = fields.Text(string="Notes")
    company_id = fields.Many2one(
        "res.company",
        related="warehouse_id.company_id",
        store=True,
        readonly=True,
    )
    line_ids = fields.One2many(
        "smart.inbound.receipt.line",
        "receipt_id",
        string="Products",
        copy=True,
    )
    component_line_ids = fields.One2many(
        "smart.inbound.receipt.component.line",
        "receipt_id",
        string="Components",
        copy=True,
    )
    picking_id = fields.Many2one(
        "stock.picking",
        string="Linked Stock Receipt",
        readonly=True,
        copy=False,
    )
    component_receipt_ids = fields.One2many(
        "smart.component.receipt",
        "inbound_receipt_id",
        string="Component Receipts",
        readonly=True,
        copy=False,
    )
    product_line_count = fields.Integer(compute="_compute_line_counts")
    component_line_count = fields.Integer(compute="_compute_line_counts")

    @api.depends("line_ids", "component_line_ids")
    def _compute_line_counts(self):
        for receipt in self:
            receipt.product_line_count = len(receipt.line_ids)
            receipt.component_line_count = len(receipt.component_line_ids)

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        warehouse = self.env["res.users"]._get_smart_inventory_warehouse()
        if warehouse:
            res.setdefault("warehouse_id", warehouse.id)
            res.setdefault("picking_type_id", warehouse.in_type_id.id)
        if res.get("picking_type_id"):
            loc_vals = self._location_vals_from_picking_type(res["picking_type_id"], res.get("warehouse_id"))
            res.setdefault("location_id", loc_vals.get("location_id"))
            res.setdefault("location_dest_id", loc_vals.get("location_dest_id"))
        return res

    @api.model
    def _location_vals_from_picking_type(self, picking_type_id, warehouse_id=None):
        """Default supplier / stock locations for an incoming operation."""
        picking_type = self.env["stock.picking.type"].browse(picking_type_id)
        warehouse = self.env["stock.warehouse"].browse(warehouse_id) if warehouse_id else picking_type.warehouse_id
        src = picking_type.default_location_src_id
        if not src:
            src = self.env.ref("stock.stock_location_suppliers", raise_if_not_found=False)
        if not src:
            src = self.env["stock.location"].search(
                [("usage", "=", "supplier"), ("company_id", "in", [False, picking_type.company_id.id])],
                limit=1,
            )
        dest = picking_type.default_location_dest_id
        if not dest and warehouse:
            dest = warehouse.lot_stock_id
        vals = {}
        if src:
            vals["location_id"] = src.id
        if dest:
            vals["location_dest_id"] = dest.id
        return vals

    def _resolve_picking_locations(self):
        """Return (source, destination) locations, filling receipt fields if empty."""
        self.ensure_one()
        picking_type = self.picking_type_id
        if not picking_type:
            raise UserError(_("Select an operation type before confirming."))

        loc_vals = self._location_vals_from_picking_type(picking_type.id, self.warehouse_id.id)
        src = self.location_id or self.env["stock.location"].browse(loc_vals.get("location_id"))
        dest = self.location_dest_id or self.env["stock.location"].browse(loc_vals.get("location_dest_id"))

        if not src or not dest:
            raise UserError(
                _(
                    "Missing warehouse locations for this receipt. "
                    "Open Inventory → Configuration → Warehouses and check the incoming operation type, "
                    "or enable multi-locations and set Source / Destination on the receipt."
                )
            )

        if not self.location_id or not self.location_dest_id:
            self.write(
                {
                    "location_id": src.id,
                    "location_dest_id": dest.id,
                }
            )
        return src, dest

    @api.onchange("warehouse_id")
    def _onchange_warehouse_id(self):
        if self.warehouse_id:
            self.picking_type_id = self.warehouse_id.in_type_id
            self._apply_picking_type_locations()

    @api.onchange("picking_type_id")
    def _onchange_picking_type_id(self):
        self._apply_picking_type_locations()

    def _apply_picking_type_locations(self):
        if not self.picking_type_id:
            return
        loc_vals = self._location_vals_from_picking_type(
            self.picking_type_id.id,
            self.warehouse_id.id if self.warehouse_id else None,
        )
        if loc_vals.get("location_id"):
            self.location_id = loc_vals["location_id"]
        if loc_vals.get("location_dest_id"):
            self.location_dest_id = loc_vals["location_dest_id"]

    @api.onchange("partner_id")
    def _onchange_partner_id_supplier_code(self):
        if self.partner_id:
            partner = self.partner_id
            code = partner.ref or partner.vat or partner.company_registry
            if code:
                self.partner_ref = code

    @api.onchange("purchase_order_id")
    def _onchange_purchase_order_id(self):
        if not self.purchase_order_id:
            return
        po = self.purchase_order_id
        self.partner_id = po.partner_id
        if po.partner_ref:
            self.partner_ref = po.partner_ref
        elif po.partner_id:
            partner = po.partner_id
            self.partner_ref = partner.ref or partner.vat or partner.company_registry or self.partner_ref
        self.origin = po.name
        if po.picking_type_id:
            self.picking_type_id = po.picking_type_id
        self._apply_picking_type_locations()
        product_commands = []
        component_commands = []
        for pol in po.order_line.filtered(lambda l: l.product_qty):
            if pol.smart_component_id:
                component_commands.append(
                    (
                        0,
                        0,
                        {
                            "component_id": pol.smart_component_id.id,
                            "quantity": pol.product_qty,
                            "note": pol.name or pol.smart_component_id.name,
                        },
                    )
                )
            elif pol.product_id and product_is_storable(pol.product_id):
                product_commands.append(
                    (
                        0,
                        0,
                        {
                            "product_id": pol.product_id.id,
                            "name": pol.name or pol.product_id.display_name,
                            "quantity": pol.product_qty,
                            "product_uom_id": (
                                pol.product_uom.id or pol.product_id.uom_id.id
                            ),
                        },
                    )
                )
        if product_commands:
            self.line_ids = [(5, 0, 0)] + product_commands
        if component_commands:
            self.component_line_ids = [(5, 0, 0)] + component_commands

    @api.model_create_multi
    def create(self, vals_list):
        seq = self.env["ir.sequence"]
        for vals in vals_list:
            if vals.get("name", _("New")) == _("New"):
                vals["name"] = seq.next_by_code("smart.inbound.receipt") or _("New")
            if vals.get("warehouse_id") and not vals.get("picking_type_id"):
                warehouse = self.env["stock.warehouse"].browse(vals["warehouse_id"])
                if warehouse.in_type_id:
                    vals["picking_type_id"] = warehouse.in_type_id.id
            if vals.get("picking_type_id"):
                loc_vals = self._location_vals_from_picking_type(
                    vals["picking_type_id"],
                    vals.get("warehouse_id"),
                )
                vals.setdefault("location_id", loc_vals.get("location_id"))
                vals.setdefault("location_dest_id", loc_vals.get("location_dest_id"))
        return super().create(vals_list)

    def write(self, vals):
        res = super().write(vals)
        if {"warehouse_id", "picking_type_id"} & set(vals):
            for receipt in self.filtered(lambda r: r.state == "draft"):
                loc_vals = receipt._location_vals_from_picking_type(
                    receipt.picking_type_id.id,
                    receipt.warehouse_id.id,
                )
                patch = {}
                if not receipt.location_id and loc_vals.get("location_id"):
                    patch["location_id"] = loc_vals["location_id"]
                if not receipt.location_dest_id and loc_vals.get("location_dest_id"):
                    patch["location_dest_id"] = loc_vals["location_dest_id"]
                if patch:
                    receipt.write(patch)
        return res

    def _check_can_confirm(self):
        self.ensure_one()
        if self.state != "draft":
            raise UserError(_("Only draft receipts can be confirmed."))
        empty_lines = self.line_ids.filtered(lambda line: not line.product_id)
        if empty_lines:
            empty_lines.unlink()
        self.line_ids._set_product_uom_from_product()
        if not self.line_ids and not self.component_line_ids:
            raise UserError(_("Add at least one product line or component line."))

    def _create_stock_picking(self):
        self.ensure_one()
        if not self.line_ids:
            return self.env["stock.picking"]

        picking_type = self.picking_type_id
        if picking_type.code != "incoming":
            raise UserError(_("Operation type must be an incoming receipt."))

        src, dest = self._resolve_picking_locations()
        picking_vals = {
            "picking_type_id": picking_type.id,
            "partner_id": self.partner_id.id,
            "location_id": src.id,
            "location_dest_id": dest.id,
            "origin": self.origin or self.name,
            "scheduled_date": self.scheduled_date,
            "company_id": self.company_id.id,
            "smart_inbound_receipt_id": self.id,
            "user_id": self.user_id.id,
        }
        if self.partner_ref and "partner_ref" in self.env["stock.picking"]._fields:
            picking_vals["partner_ref"] = self.partner_ref
        if self.purchase_order_id:
            picking_vals["purchase_id"] = self.purchase_order_id.id
        picking = self.env["stock.picking"].create(picking_vals)
        Move = self.env["stock.move"]
        for line in self.line_ids.filtered("product_id"):
            if not line.product_uom_id:
                raise UserError(
                    _("Set a unit of measure for product line: %s")
                    % (line.name or line.product_id.display_name)
                )
            Move.create(
                {
                    "name": line.name or line.product_id.display_name,
                    "product_id": line.product_id.id,
                    "product_uom_qty": line.quantity,
                    "product_uom": line.product_uom_id.id,
                    "picking_id": picking.id,
                    "location_id": picking.location_id.id,
                    "location_dest_id": picking.location_dest_id.id,
                    "company_id": self.company_id.id,
                }
            )
        picking.action_confirm()
        for move in picking.move_ids:
            move.quantity = move.product_uom_qty
        picking.button_validate()
        return picking

    def _create_component_receipts(self):
        self.ensure_one()
        ComponentReceipt = self.env["smart.component.receipt"]
        receipts = ComponentReceipt
        for line in self.component_line_ids:
            comp_receipt = ComponentReceipt.create(
                {
                    "component_id": line.component_id.id,
                    "warehouse_id": self.warehouse_id.id,
                    "date": self.scheduled_date,
                    "quantity": line.quantity,
                    "unit_codes_text": line.unit_codes_text,
                    "origin": self.origin or self.name,
                    "note": line.note,
                    "inbound_receipt_id": self.id,
                }
            )
            comp_receipt.action_receive()
            receipts |= comp_receipt
        return receipts

    def action_confirm(self):
        for receipt in self:
            receipt._check_can_confirm()
            picking = receipt._create_stock_picking()
            receipt._create_component_receipts()
            receipt.write(
                {
                    "state": "done",
                    "picking_id": picking.id if picking else False,
                    "date_done": fields.Datetime.now(),
                }
            )
            receipt.component_line_ids.mapped("component_id")._invalidate_stock_overview()
        return True

    def action_cancel(self):
        for receipt in self.filtered(lambda r: r.state == "draft"):
            components = receipt.component_line_ids.mapped("component_id")
            receipt.state = "cancel"
            components._invalidate_stock_overview()
        return True

    def action_reset_draft(self):
        raise UserError(_("Confirmed inbound receipts cannot be reset to draft."))

    def action_reverse(self):
        for receipt in self:
            if receipt.state != "done":
                raise UserError(_("Only confirmed inbound receipts can be reversed."))
            receipt._check_can_reverse_document()
            for comp_receipt in receipt.component_receipt_ids.filtered(
                lambda r: r.state == "done"
            ):
                comp_receipt.write({"reverse_reason": receipt.reverse_reason})
                comp_receipt.action_reverse()
            if receipt.picking_id:
                receipt._reverse_stock_picking(receipt.picking_id)
            receipt.write(
                {
                    "state": "cancel",
                    "reversed_by_id": self.env.user.id,
                    "reversed_at": fields.Datetime.now(),
                }
            )
            receipt.component_line_ids.mapped("component_id")._invalidate_stock_overview()
        return True

    def action_print(self):
        return self.env.ref(
            "smart_inventory.action_report_smart_inbound_receipt"
        ).report_action(self)

    def action_view_picking(self):
        self.ensure_one()
        if not self.picking_id:
            raise UserError(_("No stock receipt was created for this document."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Stock Receipt"),
            "res_model": "stock.picking",
            "view_mode": "form",
            "res_id": self.picking_id.id,
        }

    def action_view_component_receipts(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Receipts"),
            "res_model": "smart.component.receipt",
            "view_mode": "tree,form",
            "domain": [("inbound_receipt_id", "=", self.id)],
        }


class SmartInboundReceiptLine(models.Model):
    _name = "smart.inbound.receipt.line"
    _description = "Inbound Receipt Product Line"
    _order = "sequence, id"

    receipt_id = fields.Many2one(
        "smart.inbound.receipt",
        string="Inbound Receipt",
        required=True,
        ondelete="cascade",
    )
    sequence = fields.Integer(default=10)
    product_id = fields.Many2one(
        "product.product",
        string="Product",
        required=True,
        domain=lambda self: product_storable_domain(self.env),
    )
    product_default_code = fields.Char(
        related="product_id.default_code",
        string="Internal Ref.",
        readonly=True,
    )
    name = fields.Char(string="Description")
    product_uom_id = fields.Many2one(
        "uom.uom",
        string="UoM",
        required=True,
    )
    quantity = fields.Float(string="Quantity", default=1.0, required=True)

    def _set_product_uom_from_product(self):
        for line in self.filtered("product_id"):
            if not line.product_uom_id:
                line.product_uom_id = line.product_id.uom_id

    @api.model_create_multi
    def create(self, vals_list):
        Product = self.env["product.product"]
        prepared = []
        for vals in vals_list:
            vals = dict(vals)
            if vals.get("product_id") and not vals.get("product_uom_id"):
                product = Product.browse(vals["product_id"])
                vals["product_uom_id"] = product.uom_id.id
            prepared.append(vals)
        lines = super().create(prepared)
        lines._set_product_uom_from_product()
        return lines

    def write(self, vals):
        res = super().write(vals)
        if vals.get("product_id"):
            self._set_product_uom_from_product()
        return res

    @api.onchange("product_id")
    def _onchange_product_id(self):
        if self.product_id:
            self.name = self.product_id.display_name
            self.product_uom_id = self.product_id.uom_id

    @api.constrains("quantity")
    def _check_quantity(self):
        for line in self:
            if line.quantity <= 0:
                raise ValidationError(_("Product quantity must be greater than zero."))


class SmartInboundReceiptComponentLine(models.Model):
    _name = "smart.inbound.receipt.component.line"
    _description = "Inbound Receipt Component Line"
    _order = "sequence, id"

    receipt_id = fields.Many2one(
        "smart.inbound.receipt",
        string="Inbound Receipt",
        required=True,
        ondelete="cascade",
    )
    sequence = fields.Integer(default=10)
    component_id = fields.Many2one(
        "smart.component",
        string="Component",
        required=True,
        ondelete="restrict",
    )
    use_unit_tracking = fields.Boolean(related="component_id.use_unit_tracking", readonly=True)
    quantity = fields.Float(
        string="Quantity",
        default=1.0,
        help="Bulk quantity. For unit-tracked components, auto-filled from the number of unit codes.",
    )
    unit_codes_text = fields.Text(
        string="Unit serials",
        help="Required when the component uses unit tracking: enter one serial / unit code per line.",
    )
    unit_code_count = fields.Integer(
        string="Units",
        compute="_compute_unit_code_count",
        help="Number of unit codes entered (unit-tracked components only).",
    )
    note = fields.Char(string="Notes")

    @api.depends("unit_codes_text", "use_unit_tracking")
    def _compute_unit_code_count(self):
        for line in self:
            line.unit_code_count = (
                len(line._parse_unit_codes(strict=False)) if line.use_unit_tracking else 0
            )

    @api.onchange("component_id")
    def _onchange_component_id(self):
        if self.component_id.use_unit_tracking:
            self.quantity = len(self._parse_unit_codes(strict=False)) or 0.0
        elif not self.quantity:
            self.quantity = 1.0

    @api.onchange("unit_codes_text")
    def _onchange_unit_codes_text(self):
        if self.use_unit_tracking:
            self.quantity = float(len(self._parse_unit_codes(strict=False)))

    def _parse_unit_codes(self, strict=True):
        self.ensure_one()
        codes = []
        seen = set()
        for line in (self.unit_codes_text or "").splitlines():
            code = line.strip()
            if not code:
                continue
            if code in seen:
                if strict:
                    raise ValidationError(_("Duplicate unit code in list: %s") % code)
                continue
            seen.add(code)
            codes.append(code)
        return codes

    @api.constrains("quantity", "unit_codes_text", "component_id")
    def _check_component_line(self):
        for line in self:
            if line.component_id.use_unit_tracking:
                if not line._parse_unit_codes():
                    raise ValidationError(
                        _("%(name)s requires at least one unit code.")
                        % {"name": line.component_id.name}
                    )
            elif line.quantity <= 0:
                raise ValidationError(_("Component quantity must be greater than zero."))

    @api.model_create_multi
    def create(self, vals_list):
        lines = super().create(vals_list)
        lines.mapped("component_id")._invalidate_stock_overview()
        return lines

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
