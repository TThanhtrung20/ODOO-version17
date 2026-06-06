from odoo import _, api, fields, models
from odoo.exceptions import UserError

from .purchase_order import _supplier_code_from_partner


class SmartPurchaseRequest(models.Model):
    _name = "smart.purchase.request"
    _description = "Purchase / Equipment Request"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "id desc"

    name = fields.Char(
        string="Reference",
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _("New"),
    )
    request_type = fields.Selection(
        [
            ("material", "Materials / Spare Parts"),
            ("equipment", "Equipment / Asset"),
            ("service", "Service"),
        ],
        string="Request Type",
        required=True,
        default="material",
        tracking=True,
    )
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("submitted", "Submitted"),
            ("dept_approved", "Dept. Approved"),
            ("director_approved", "Director Approved"),
            ("approved", "Approved"),
            ("rejected", "Rejected"),
            ("po_created", "PO Created"),
            ("done", "Done"),
            ("cancelled", "Cancelled"),
        ],
        string="Status",
        default="draft",
        tracking=True,
        copy=False,
    )
    requester_id = fields.Many2one(
        "res.users",
        string="Requester",
        default=lambda self: self.env.user,
        required=True,
        tracking=True,
    )
    department_id = fields.Many2one(
        "hr.department",
        string="Department",
        tracking=True,
        check_company=True,
        domain="[('company_id', 'in', [company_id, False])]",
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        required=True,
    )
    warehouse_id = fields.Many2one(
        "stock.warehouse",
        string="Destination Warehouse",
        domain="[('company_id', 'in', [company_id, False])]",
        tracking=True,
    )
    vendor_id = fields.Many2one(
        "res.partner",
        string="Suggested Vendor",
        domain="[('supplier_rank', '>', 0)]",
    )
    date_request = fields.Date(
        string="Request Date",
        default=fields.Date.context_today,
        required=True,
    )
    date_required = fields.Date(string="Required By", tracking=True)
    reason = fields.Text(string="Reason / Justification")
    rejection_reason = fields.Text(string="Rejection Reason", copy=False)
    line_ids = fields.One2many(
        "smart.purchase.request.line",
        "request_id",
        string="Lines",
        copy=True,
    )
    purchase_order_id = fields.Many2one(
        "purchase.order",
        string="Purchase Order",
        copy=False,
        readonly=True,
    )
    picking_id = fields.Many2one(
        "stock.picking",
        string="Receipt",
        copy=False,
        readonly=True,
    )
    amount_total = fields.Monetary(
        string="Estimated Total",
        compute="_compute_amount_total",
        store=True,
        currency_field="currency_id",
    )
    currency_id = fields.Many2one(
        "res.currency",
        related="company_id.currency_id",
        store=True,
    )
    line_count = fields.Integer(compute="_compute_line_count")
    nvlsx_import_key = fields.Char(
        string="NVLSX Import Key",
        copy=False,
        index=True,
        readonly=True,
    )
    nvlsx_sheet = fields.Char(string="NVLSX Sheet", copy=False, readonly=True)
    nvlsx_category = fields.Char(string="NVLSX Category", copy=False, readonly=True)
    equipment_ids = fields.One2many(
        "maintenance.equipment",
        "smart_purchase_request_id",
        string="Equipment Created",
        readonly=True,
    )
    equipment_count = fields.Integer(compute="_compute_equipment_count")

    def _requires_director_approval(self):
        self.ensure_one()
        return self.request_type == "equipment"

    @api.depends("equipment_ids")
    def _compute_equipment_count(self):
        for rec in self:
            rec.equipment_count = len(rec.equipment_ids)

    @api.depends("line_ids.estimated_subtotal")
    def _compute_amount_total(self):
        for rec in self:
            rec.amount_total = sum(rec.line_ids.mapped("estimated_subtotal"))

    @api.depends("line_ids")
    def _compute_line_count(self):
        for rec in self:
            rec.line_count = len(rec.line_ids)

    def _department_from_user(self, user):
        if not user:
            return self.env["hr.department"]
        employee = self.env["hr.employee"].search([("user_id", "=", user.id)], limit=1)
        return employee.department_id if employee else self.env["hr.department"]

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if "department_id" in fields_list and not res.get("department_id"):
            dept = self._department_from_user(self.env.user)
            if dept:
                res["department_id"] = dept.id
        return res

    @api.onchange("requester_id")
    def _onchange_requester_id_department(self):
        if self.requester_id and not self.department_id:
            self.department_id = self._department_from_user(self.requester_id)

    @api.model_create_multi
    def create(self, vals_list):
        seq = self.env["ir.sequence"]
        for vals in vals_list:
            if vals.get("name", _("New")) == _("New"):
                vals["name"] = seq.next_by_code("smart.purchase.request") or _("New")
        return super().create(vals_list)

    def _check_has_lines(self):
        self.ensure_one()
        if not self.line_ids:
            raise UserError(_("Add at least one line before continuing."))

    def action_submit(self):
        for rec in self:
            rec._check_has_lines()
            if rec.state != "draft":
                raise UserError(_("Only draft requests can be submitted."))
            rec.state = "submitted"

    def action_dept_approve(self):
        for rec in self:
            if rec.state != "submitted":
                raise UserError(_("Only submitted requests can be approved by department."))
            rec.state = "dept_approved"

    def action_director_approve(self):
        for rec in self:
            if not rec._requires_director_approval():
                raise UserError(_("Only equipment requests require director approval."))
            if rec.state != "dept_approved":
                raise UserError(_("Only department-approved equipment requests can be approved by the board."))
            rec.state = "director_approved"

    def action_approve(self):
        for rec in self:
            if rec._requires_director_approval():
                if rec.state != "director_approved":
                    raise UserError(
                        _("Equipment requests need board approval before purchasing can approve.")
                    )
            elif rec.state != "dept_approved":
                raise UserError(_("Only department-approved requests can be approved by purchasing."))
            rec.state = "approved"

    def action_reject(self):
        for rec in self:
            if rec.state in ("done", "cancelled", "po_created"):
                raise UserError(_("Cannot reject this request."))
            rec.state = "rejected"

    def action_reset_draft(self):
        for rec in self:
            if rec.state not in ("rejected", "draft"):
                raise UserError(_("Only rejected requests can be reset to draft."))
            rec.write({"state": "draft", "rejection_reason": False})

    def action_cancel(self):
        for rec in self:
            if rec.state == "po_created":
                raise UserError(_("Cancel the purchase order first."))
            rec.state = "cancelled"

    def action_create_purchase_order(self):
        self.ensure_one()
        if self.state != "approved":
            raise UserError(_("Only approved requests can create a purchase order."))
        self._check_has_lines()

        po_vals = {
            "partner_id": self.vendor_id.id,
            "origin": self.name,
            "company_id": self.company_id.id,
            "smart_purchase_request_id": self.id,
        }
        if not po_vals["partner_id"]:
            vendor = self.line_ids.mapped("product_id.seller_ids")[:1]
            if vendor:
                po_vals["partner_id"] = vendor.partner_id.id
        if not po_vals["partner_id"]:
            raise UserError(
                _("Set a suggested vendor on the request, or configure a vendor on the products.")
            )

        partner = self.env["res.partner"].browse(po_vals["partner_id"])
        po_vals["partner_ref"] = _supplier_code_from_partner(partner)

        po = self.env["purchase.order"].create(po_vals)
        POLine = self.env["purchase.order.line"]
        for line in self.line_ids:
            if not line.product_id:
                raise UserError(_("Each line needs a product to create a purchase order."))
            POLine.create(
                {
                    "order_id": po.id,
                    "product_id": line.product_id.id,
                    "name": line.name or line.product_id.display_name,
                    "product_qty": line.quantity,
                    "product_uom": line.product_uom_id.id,
                    "price_unit": line.estimated_price or line.product_id.standard_price,
                    "date_planned": fields.Datetime.now(),
                }
            )

        self.write({"state": "po_created", "purchase_order_id": po.id})
        return {
            "type": "ir.actions.act_window",
            "name": _("Purchase Order"),
            "res_model": "purchase.order",
            "res_id": po.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_view_purchase_order(self):
        self.ensure_one()
        if not self.purchase_order_id:
            raise UserError(_("No purchase order linked yet."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Purchase Order"),
            "res_model": "purchase.order",
            "res_id": self.purchase_order_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_view_receipt(self):
        self.ensure_one()
        pickings = self.purchase_order_id.picking_ids if self.purchase_order_id else self.env["stock.picking"]
        if not pickings:
            raise UserError(_("No receipt found. Confirm the purchase order first."))
        action = self.env["ir.actions.actions"]._for_xml_id("stock.action_picking_tree_incoming")
        if len(pickings) == 1:
            action.update({"view_mode": "form", "res_id": pickings.id, "views": [(False, "form")]})
        else:
            action["domain"] = [("id", "in", pickings.ids)]
        return action

    def action_view_equipment(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("maintenance.hr_equipment_action")
        action["domain"] = [("id", "in", self.equipment_ids.ids)]
        if self.equipment_count == 1:
            action.update({"view_mode": "form", "res_id": self.equipment_ids.id, "views": [(False, "form")]})
        return action

    def _register_equipment_from_picking(self, picking):
        """Create maintenance equipment records when an equipment request is received."""
        self.ensure_one()
        if self.request_type != "equipment":
            return

        Equipment = self.env["maintenance.equipment"].sudo()
        partner = self.vendor_id or picking.partner_id

        for move in picking.move_ids.filtered(lambda m: m.state == "done" and m.quantity):
            line = self.line_ids.filtered(lambda ln: ln.product_id == move.product_id)[:1]
            qty = max(1, int(move.quantity))
            existing = Equipment.search_count(
                [
                    ("smart_purchase_request_id", "=", self.id),
                    ("name", "=", move.product_id.display_name),
                ]
            )
            for idx in range(qty - existing):
                seq_no = existing + idx + 1
                asset_code = f"{self.name}/{move.product_id.default_code or move.product_id.id}/{seq_no}"
                Equipment.create(
                    {
                        "name": move.product_id.display_name,
                        "smart_purchase_request_id": self.id,
                        "smart_asset_code": asset_code,
                        "smart_equipment_status": "active",
                        "partner_id": partner.id if partner else False,
                        "partner_ref": self.purchase_order_id.partner_ref if self.purchase_order_id else False,
                        "model": move.product_id.default_code or move.product_id.name,
                        "cost": line.estimated_price if line else move.product_id.standard_price,
                        "company_id": self.company_id.id,
                        "assign_date": fields.Date.context_today(self),
                    }
                )

        incoming = self.purchase_order_id.picking_ids.filtered(
            lambda p: p.picking_type_code == "incoming"
        )
        self._mark_done_if_fully_received(picking)

    def _mark_done_if_fully_received(self, picking):
        self.ensure_one()
        if not self.purchase_order_id:
            return
        incoming = self.purchase_order_id.picking_ids.filtered(
            lambda p: p.picking_type_code == "incoming"
        )
        if incoming and all(p.state == "done" for p in incoming):
            self.write({"state": "done", "picking_id": picking.id})


class SmartPurchaseRequestLine(models.Model):
    _name = "smart.purchase.request.line"
    _description = "Purchase Request Line"
    _order = "sequence, id"

    request_id = fields.Many2one(
        "smart.purchase.request",
        string="Request",
        required=True,
        ondelete="cascade",
    )
    sequence = fields.Integer(default=10)
    product_id = fields.Many2one(
        "product.product",
        string="Product",
        domain="[('purchase_ok', '=', True)]",
    )
    name = fields.Char(string="Description")
    quantity = fields.Float(string="Quantity", default=1.0, required=True)
    product_uom_id = fields.Many2one(
        "uom.uom",
        string="UoM",
        compute="_compute_product_uom",
        store=True,
        readonly=False,
        precompute=True,
    )
    estimated_price = fields.Float(string="Est. Unit Price")
    estimated_subtotal = fields.Monetary(
        string="Est. Subtotal",
        compute="_compute_estimated_subtotal",
        store=True,
        currency_field="currency_id",
    )
    currency_id = fields.Many2one(related="request_id.currency_id")
    notes = fields.Char(string="Notes")
    state = fields.Selection(related="request_id.state", store=True)

    @api.depends("product_id")
    def _compute_product_uom(self):
        for line in self:
            line.product_uom_id = line.product_id.uom_id if line.product_id else False

    @api.depends("quantity", "estimated_price", "product_id")
    def _compute_estimated_subtotal(self):
        for line in self:
            price = line.estimated_price or (line.product_id.standard_price if line.product_id else 0.0)
            line.estimated_subtotal = line.quantity * price

    @api.onchange("product_id")
    def _onchange_product_id(self):
        if self.product_id:
            self.name = self.product_id.display_name
            self.estimated_price = self.product_id.standard_price
