from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class SmartComponentIssue(models.Model):
    _name = "smart.component.issue"
    _inherit = ["smart.warehouse.mixin", "smart.stock.reverse.mixin"]
    _description = "Component Issue"
    _order = "scheduled_date desc, id desc"

    name = fields.Char(string="Reference", readonly=True, copy=False, default=lambda self: _("New"))
    state = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("partial", "Partially Picked"),
            ("done", "Done"),
            ("cancel", "Cancelled"),
        ],
        string="Status",
        default="draft",
        required=True,
        copy=False,
    )
    issue_type = fields.Selection(
        selection=[
            ("assembly", "Product Assembly"),
            ("production", "Production"),
            ("internal", "Internal Use"),
            ("scrap", "Scrap / Damaged"),
        ],
        string="Issue Type",
        default="assembly",
        required=True,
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
    scheduled_date = fields.Datetime(
        string="Scheduled Date",
        default=fields.Datetime.now,
        required=True,
    )
    date_done = fields.Datetime(string="Done Date", readonly=True, copy=False)
    product_tmpl_id = fields.Many2one(
        "product.template",
        string="Product Template",
        ondelete="set null",
        check_company=True,
    )
    product_id = fields.Many2one(
        "product.product",
        string="Product Variant",
        ondelete="set null",
        domain="[('product_tmpl_id', '=', product_tmpl_id)]",
        check_company=True,
    )
    production_reference = fields.Char(
        string="Production Order",
        help="Manufacturing order or work order reference.",
    )
    origin = fields.Char(
        string="Source Document",
        help="Purchase request, production order, or other reference.",
    )
    note = fields.Text(string="Notes")
    user_id = fields.Many2one(
        "res.users",
        string="Confirmed By",
        default=lambda self: self.env.user,
        check_company=True,
        help="User who confirmed the issue and deducted stock.",
    )
    line_ids = fields.One2many(
        "smart.component.issue.line",
        "issue_id",
        string="Components",
        copy=True,
    )
    line_count = fields.Integer(compute="_compute_line_count")
    checked_line_count = fields.Integer(
        string="Checked Lines",
        compute="_compute_checklist_progress",
    )
    picked_line_count = fields.Integer(
        string="Picked Lines",
        compute="_compute_checklist_progress",
    )
    checklist_progress = fields.Char(
        string="Checklist",
        compute="_compute_checklist_progress",
    )
    usage_ids = fields.One2many(
        "smart.component.usage",
        "issue_id",
        string="Usage Records",
        readonly=True,
        copy=False,
    )
    usage_count = fields.Integer(compute="_compute_usage_count")
    component_picker = fields.Char(
        string="Component Picker",
        compute="_compute_component_picker",
    )

    def _compute_component_picker(self):
        for issue in self:
            issue.component_picker = ""

    @api.depends("line_ids")
    def _compute_line_count(self):
        for issue in self:
            issue.line_count = len(issue.line_ids)

    @api.depends("line_ids", "line_ids.is_checked", "line_ids.usage_id")
    def _compute_checklist_progress(self):
        for issue in self:
            total = len(issue.line_ids)
            checked = len(issue.line_ids.filtered("is_checked"))
            picked = len(issue.line_ids.filtered("usage_id"))
            issue.checked_line_count = checked
            issue.picked_line_count = picked
            if picked:
                issue.checklist_progress = f"{picked}/{total} picked"
            else:
                issue.checklist_progress = f"{checked}/{total}" if total else "0/0"

    @api.depends("usage_ids")
    def _compute_usage_count(self):
        for issue in self:
            issue.usage_count = len(issue.usage_ids)

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        warehouse = self.env["res.users"]._get_smart_inventory_warehouse()
        if warehouse:
            res.setdefault("warehouse_id", warehouse.id)
        return res

    @api.onchange("product_id")
    def _onchange_product_id(self):
        if self.product_id:
            self.product_tmpl_id = self.product_id.product_tmpl_id

    @api.model_create_multi
    def create(self, vals_list):
        seq = self.env["ir.sequence"]
        for vals in vals_list:
            if vals.get("name", _("New")) == _("New"):
                vals["name"] = seq.next_by_code("smart.component.issue") or _("New")
        issues = super().create(vals_list)
        issues.mapped("line_ids.component_id")._invalidate_stock_overview()
        return issues

    def write(self, vals):
        components = self.mapped("line_ids.component_id")
        res = super().write(vals)
        (components | self.mapped("line_ids.component_id"))._invalidate_stock_overview()
        return res

    def unlink(self):
        for issue in self:
            if issue.state in ("done", "partial") or issue.line_ids.filtered("usage_id"):
                raise UserError(_("Confirmed or partially picked issues cannot be deleted."))
        components = self.mapped("line_ids.component_id")
        res = super().unlink()
        components._invalidate_stock_overview()
        return True

    def _check_can_confirm(self):
        self.ensure_one()
        if self.state not in ("draft", "partial"):
            raise UserError(_("Only draft or partially picked issues can be confirmed."))
        empty_lines = self.line_ids.filtered(lambda line: not line.component_id)
        if empty_lines:
            empty_lines.unlink()
        if not self.line_ids:
            raise UserError(_("Add at least one component line."))
        unchecked = self.line_ids.filtered(lambda line: not line.is_checked)
        if unchecked:
            names = ", ".join(unchecked.mapped("component_id.name"))
            raise UserError(
                _("Check all material lines on the pick list before confirming.\nMissing: %s")
                % names
            )

    def _lines_pending_confirm(self):
        self.ensure_one()
        return self.line_ids.filtered(lambda line: line.is_checked and not line.usage_id)

    def _finalize_after_pick(self):
        self.ensure_one()
        total = len(self.line_ids)
        picked = len(self.line_ids.filtered("usage_id"))
        vals = {"user_id": self.env.user.id}
        if picked >= total:
            vals.update(
                {
                    "state": "done",
                    "date_done": fields.Datetime.now(),
                }
            )
        elif picked > 0:
            vals["state"] = "partial"
        self.write(vals)

    def action_confirm_picked_lines(self):
        for issue in self.filtered(lambda item: item.state in ("draft", "partial")):
            lines = issue._lines_pending_confirm()
            if not lines:
                raise UserError(
                    _("Tick at least one line that is not yet picked, then confirm picked lines.")
                )
            for line in lines:
                line._confirm_issue()
            issue._finalize_after_pick()
            issue.mapped("line_ids.component_id")._invalidate_stock_overview()
        return True

    def action_confirm(self):
        for issue in self.filtered(lambda item: item.state in ("draft", "partial")):
            issue._check_can_confirm()
            for line in issue.line_ids.filtered(lambda ln: not ln.usage_id):
                line._confirm_issue()
            issue.write(
                {
                    "state": "done",
                    "date_done": fields.Datetime.now(),
                    "user_id": self.env.user.id,
                }
            )
            issue.mapped("line_ids.component_id")._invalidate_stock_overview()
        return True

    def action_reverse(self):
        for issue in self.filtered(lambda item: item.state in ("done", "partial")):
            issue._check_can_reverse_document()
            for line in issue.line_ids.filtered("usage_id"):
                line._reverse_issue()
            issue.write(
                {
                    "state": "cancel",
                    "reversed_by_id": self.env.user.id,
                    "reversed_at": fields.Datetime.now(),
                }
            )
            issue.mapped("line_ids.component_id")._invalidate_stock_overview()
        return True

    def action_cancel(self):
        for issue in self.filtered(lambda item: item.state in ("draft", "partial")):
            components = issue.line_ids.mapped("component_id")
            issue.line_ids._unlink_clear_product_lines()
            issue.state = "cancel"
            components._invalidate_stock_overview()
        return True

    def action_reset_draft(self):
        raise UserError(_("Use Reverse (stock manager) to undo a confirmed issue."))

    def action_print(self):
        return self.env.ref(
            "smart_inventory.action_report_smart_component_issue"
        ).report_action(self)

    def action_view_usage(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Usage"),
            "res_model": "smart.component.usage",
            "view_mode": "tree",
            "domain": [("issue_id", "=", self.id)],
        }

    def action_open_component_picker(self):
        self.ensure_one()
        return {
            "type": "ir.actions.client",
            "tag": "smart_component_issue_picker",
            "name": _("Pick Components"),
            "params": {"issue_id": self.id},
        }

    def action_picker_add_component(self, component_id):
        self.ensure_one()
        if self.state not in ("draft", "partial"):
            raise UserError(_("You can only add components on draft or partially picked issues."))
        component = self.env["smart.component"].browse(component_id).exists()
        if not component:
            raise UserError(_("Select a component to add."))
        if self.warehouse_id and component.warehouse_id and component.warehouse_id != self.warehouse_id:
            raise UserError(_("This component belongs to another warehouse."))

        line_vals = {
            "issue_id": self.id,
            "component_id": component.id,
            "product_tmpl_id": self.product_tmpl_id.id if self.product_tmpl_id else False,
            "product_id": self.product_id.id if self.product_id else False,
        }
        if component.use_unit_tracking:
            used_codes = set()
            for line in self.line_ids.filtered(lambda ln: ln.component_id == component):
                used_codes.update(line._parse_unit_codes(strict=False))
            unit = component.unit_ids.filtered(
                lambda item: item.state == "in_stock" and item.unit_code not in used_codes
            )[:1]
            if not unit:
                raise UserError(_("No available unit code for %s.") % component.display_name)
            line_vals.update(
                {
                    "quantity": 1.0,
                    "unit_codes_text": unit.unit_code,
                }
            )
        else:
            existing = self.line_ids.filtered(
                lambda ln: ln.component_id == component and not ln.usage_id
            )[:1]
            if existing:
                existing.quantity += 1.0
                return True
            line_vals["quantity"] = 1.0

        self.env["smart.component.issue.line"].create(line_vals)
        return True

    @api.model
    def _prepare_from_product_component_lines(self, component_lines, warehouse=None):
        """Build issue header and line vals from planned product component lines."""
        if not component_lines:
            raise UserError(_("No planned component lines to issue."))
        first = component_lines[0]
        product_tmpl = first.product_tmpl_id
        product = first.product_id
        warehouse = warehouse or self.env["res.users"]._get_smart_inventory_warehouse()
        if not warehouse:
            raise UserError(_("Configure a default warehouse for Smart Inventory."))

        line_vals = []
        for comp_line in component_lines:
            if comp_line.is_consumed or comp_line.issue_line_id:
                continue
            if comp_line.component_id.use_unit_tracking and not comp_line.unit_ids:
                raise UserError(
                    _("Select unit code(s) for %(component)s on the product before creating an issue.")
                    % {"component": comp_line.component_id.name}
                )
            line_vals.append(
                (
                    0,
                    0,
                    {
                        "component_id": comp_line.component_id.id,
                        "quantity": comp_line.quantity,
                        "unit_codes_text": (
                            "\n".join(comp_line.unit_ids.mapped("unit_code"))
                            if comp_line.component_id.use_unit_tracking
                            else False
                        ),
                        "product_tmpl_id": comp_line.product_tmpl_id.id,
                        "product_id": comp_line.product_id.id if comp_line.product_id else False,
                        "product_component_line_id": comp_line.id,
                    },
                )
            )
        if not line_vals:
            raise UserError(_("All component lines are already issued or on a draft issue."))

        return {
            "issue_type": "assembly",
            "warehouse_id": warehouse.id,
            "product_tmpl_id": product_tmpl.id,
            "product_id": product.id if product else False,
            "origin": product_tmpl.display_name,
            "line_ids": line_vals,
        }


class SmartComponentIssueLine(models.Model):
    _name = "smart.component.issue.line"
    _description = "Component Issue Line"
    _order = "sequence, id"

    issue_id = fields.Many2one(
        "smart.component.issue",
        string="Component Issue",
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
        help="Bulk quantity. For unit-tracked components, auto-filled from unit codes.",
    )
    unit_codes_text = fields.Text(
        string="Unit Codes",
        help="One unit code per line (for components tracked by unit code).",
    )
    unit_code_count = fields.Integer(
        string="Units",
        compute="_compute_unit_code_count",
    )
    unit_ids = fields.Many2many(
        "smart.component.unit",
        string="Units Issued",
        readonly=True,
        copy=False,
    )
    product_tmpl_id = fields.Many2one(
        "product.template",
        string="Product Template",
        ondelete="set null",
    )
    product_id = fields.Many2one(
        "product.product",
        string="Product Variant",
        ondelete="set null",
        domain="[('product_tmpl_id', '=', product_tmpl_id)]",
    )
    product_component_line_id = fields.Many2one(
        "smart.product.component.line",
        string="Product Component Line",
        ondelete="set null",
        copy=False,
        index=True,
    )
    usage_id = fields.Many2one(
        "smart.component.usage",
        string="Usage Record",
        readonly=True,
        copy=False,
        ondelete="set null",
    )
    note = fields.Char(string="Notes")
    is_checked = fields.Boolean(
        string="Checked",
        default=False,
        help="Tick when this material is verified on the pick list.",
    )
    is_picked = fields.Boolean(
        string="Picked",
        compute="_compute_is_picked",
        store=True,
    )
    picked_by_id = fields.Many2one(
        "res.users",
        string="Picked By",
        readonly=True,
        copy=False,
        help="User who ticked Checked for this line.",
    )
    picked_at = fields.Datetime(
        string="Picked At",
        readonly=True,
        copy=False,
        help="Time when this line was checked on the pick list.",
    )
    state = fields.Selection(related="issue_id.state", store=True, readonly=True)

    @api.depends("usage_id")
    def _compute_is_picked(self):
        for line in self:
            line.is_picked = bool(line.usage_id)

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

    @api.onchange("product_id")
    def _onchange_product_id(self):
        if self.product_id:
            self.product_tmpl_id = self.product_id.product_tmpl_id

    def _parse_unit_codes(self, strict=True):
        self.ensure_one()
        codes = []
        seen = set()
        for row in (self.unit_codes_text or "").splitlines():
            code = row.strip()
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
    def _check_issue_line(self):
        for line in self:
            if line.issue_id.state not in ("draft", "partial"):
                continue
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
        for line in lines:
            if line.product_component_line_id and not line.product_component_line_id.issue_line_id:
                line.product_component_line_id.issue_line_id = line.id
        lines.mapped("component_id")._invalidate_stock_overview()
        return lines

    def write(self, vals):
        if "is_checked" in vals:
            blocked = self.filtered(lambda line: line.usage_id)
            if blocked:
                raise UserError(
                    _("Cannot change checklist on picked lines: %s")
                    % ", ".join(blocked.mapped("component_id.name"))
                )
        if "is_checked" in vals and any(line.state in ("draft", "partial") for line in self):
            vals = dict(vals)
            if vals["is_checked"]:
                vals.setdefault("picked_by_id", self.env.user.id)
                vals.setdefault("picked_at", fields.Datetime.now())
            else:
                vals["picked_by_id"] = False
                vals["picked_at"] = False
        components = self.mapped("component_id")
        res = super().write(vals)
        (components | self.mapped("component_id"))._invalidate_stock_overview()
        return res

    def unlink(self):
        self._unlink_clear_product_lines()
        components = self.mapped("component_id")
        res = super().unlink()
        components._invalidate_stock_overview()
        return res

    def _unlink_clear_product_lines(self):
        for line in self:
            if line.product_component_line_id and line.product_component_line_id.issue_line_id == line:
                line.product_component_line_id.issue_line_id = False

    def _resolve_unit_ids(self):
        self.ensure_one()
        codes = self._parse_unit_codes()
        units = self.env["smart.component.unit"].search(
            [
                ("component_id", "=", self.component_id.id),
                ("unit_code", "in", codes),
            ]
        )
        found = set(units.mapped("unit_code"))
        missing = [code for code in codes if code not in found]
        if missing:
            raise UserError(
                _("Unknown unit codes for %(component)s: %(codes)s")
                % {"component": self.component_id.name, "codes": ", ".join(missing)}
            )
        unavailable = units.filtered(lambda unit: unit.state != "in_stock")
        if unavailable:
            bad = ", ".join(unavailable.mapped("unit_code"))
            raise UserError(_("These units are not in stock: %s") % bad)
        return units

    def _confirm_issue(self):
        self.ensure_one()
        if self.usage_id:
            return self.usage_id

        product_tmpl = self.product_tmpl_id or self.issue_id.product_tmpl_id
        product = self.product_id or self.issue_id.product_id
        note = self.note or self.issue_id.note

        picker = self.picked_by_id or self.env.user
        picked_at = self.picked_at or fields.Datetime.now()
        pick_vals = {}
        if not self.picked_by_id:
            pick_vals["picked_by_id"] = picker.id
        if not self.picked_at:
            pick_vals["picked_at"] = picked_at
        if pick_vals:
            self.write(pick_vals)

        if self.component_id.use_unit_tracking:
            units = self._resolve_unit_ids()
            usage = self.component_id.consume(
                len(units),
                product_tmpl=product_tmpl,
                product=product,
                unit_ids=units,
                line=self.product_component_line_id,
                issue_id=self.issue_id.id,
                issue_line_id=self.id,
                note=note,
                user_id=picker.id,
                picked_at=picked_at,
            )
            self.unit_ids = [(6, 0, units.ids)]
        else:
            usage = self.component_id.consume(
                self.quantity,
                product_tmpl=product_tmpl,
                product=product,
                line=self.product_component_line_id,
                issue_id=self.issue_id.id,
                issue_line_id=self.id,
                note=note,
                user_id=picker.id,
                picked_at=picked_at,
            )

        self.usage_id = usage.id
        if self.product_component_line_id and not self.product_component_line_id.is_consumed:
            self.product_component_line_id.write(
                {
                    "is_consumed": True,
                    "usage_id": usage.id,
                    "issue_line_id": self.id,
                }
            )
        return usage

    def _reverse_issue(self):
        self.ensure_one()
        if not self.usage_id:
            return
        usage = self.usage_id
        if usage.unit_ids:
            self.component_id.restore_units(usage.unit_ids, usage=usage)
        else:
            self.component_id.restore(usage.quantity, usage=usage)
        if self.product_component_line_id:
            self.product_component_line_id.write(
                {
                    "is_consumed": False,
                    "usage_id": False,
                    "issue_line_id": False,
                }
            )
        self.write(
            {
                "usage_id": False,
                "unit_ids": [(5, 0, 0)],
                "is_checked": False,
                "picked_by_id": False,
                "picked_at": False,
            }
        )
