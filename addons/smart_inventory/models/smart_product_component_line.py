from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class SmartProductComponentLine(models.Model):
    _name = "smart.product.component.line"
    _description = "Product Component Line"
    _order = "id desc"

    product_tmpl_id = fields.Many2one(
        "product.template",
        string="Product Template",
        required=True,
        ondelete="cascade",
    )
    product_id = fields.Many2one(
        "product.product",
        string="Product Variant",
        ondelete="cascade",
        domain="[('product_tmpl_id', '=', product_tmpl_id)]",
    )
    product_display_name = fields.Char(
        string="Product",
        compute="_compute_product_display_name",
    )
    component_id = fields.Many2one(
        "smart.component",
        string="Component",
        required=True,
        ondelete="restrict",
    )
    component_use_unit_tracking = fields.Boolean(
        related="component_id.use_unit_tracking",
    )
    unit_ids = fields.Many2many(
        "smart.component.unit",
        string="Unit Codes",
        domain="[('component_id', '=', component_id), ('state', '=', 'in_stock')]",
    )
    quantity = fields.Float(string="Quantity", default=1, required=True)
    is_consumed = fields.Boolean(string="Issued", default=False, readonly=True)
    usage_id = fields.Many2one("smart.component.usage", readonly=True, ondelete="set null")
    issue_line_id = fields.Many2one(
        "smart.component.issue.line",
        string="Draft Issue Line",
        readonly=True,
        copy=False,
        ondelete="set null",
    )
    component_qty_on_hand = fields.Float(
        string="Current Stock",
        compute="_compute_component_qty_on_hand",
    )

    @api.depends(
        "component_id",
        "component_id.qty_on_hand",
        "component_id.unit_in_stock_count",
        "component_id.use_unit_tracking",
    )
    def _compute_component_qty_on_hand(self):
        for line in self:
            line.component_qty_on_hand = (
                line.component_id._available_qty() if line.component_id else 0.0
            )
    component_package_count = fields.Integer(related="component_id.package_count", string="Packages Left")

    @api.depends("product_id", "product_tmpl_id")
    def _compute_product_display_name(self):
        for line in self:
            if line.product_id:
                line.product_display_name = line.product_id.display_name
            else:
                line.product_display_name = line.product_tmpl_id.display_name

    @api.onchange("component_id")
    def _onchange_component_id(self):
        self.unit_ids = [(5, 0, 0)]
        if self.component_id.use_unit_tracking:
            self.quantity = 0

    @api.onchange("unit_ids")
    def _onchange_unit_ids(self):
        if self.component_id.use_unit_tracking:
            self.quantity = len(self.unit_ids)

    @api.model
    def _m2m_command_length(self, commands, existing_ids=None):
        """Return record count after applying many2many command list."""
        if not commands:
            return len(existing_ids or [])
        ids = set(existing_ids or [])
        for command in commands:
            if command[0] == 6:
                ids = set(command[2])
            elif command[0] == 4:
                ids.add(command[1])
            elif command[0] == 3:
                ids.discard(command[1])
            elif command[0] == 5:
                ids = set()
        return len(ids)

    def _sync_quantity_from_units_vals(self, vals, current_units=None):
        """Set quantity from unit_ids commands when using unit tracking."""
        if vals.get("component_id"):
            component = self.env["smart.component"].browse(vals["component_id"])
        else:
            component = self.component_id
        if not component or not component.use_unit_tracking:
            return vals
        if "unit_ids" not in vals:
            return vals
        count = self._m2m_command_length(vals["unit_ids"], current_units.ids if current_units else None)
        vals = dict(vals, quantity=float(count))
        return vals

    @api.constrains("product_id", "product_tmpl_id")
    def _check_product_variant(self):
        for line in self:
            if line.product_id and line.product_id.product_tmpl_id != line.product_tmpl_id:
                raise ValidationError(_("The variant does not belong to the selected product template."))
            tmpl = line.product_tmpl_id
            if tmpl and tmpl.product_variant_count > 1 and not line.product_id:
                raise ValidationError(_("Please select a product variant for this component line."))

    @api.constrains("component_id", "unit_ids", "quantity", "is_consumed", "issue_line_id")
    def _check_units(self):
        for line in self:
            if line.is_consumed or line.issue_line_id:
                continue
            if not line.component_id.use_unit_tracking:
                continue
            if not line.unit_ids:
                continue
            wrong = line.unit_ids.filtered(lambda u: u.component_id != line.component_id)
            if wrong:
                raise ValidationError(_("Some unit codes do not belong to the selected component."))

    @api.model_create_multi
    def create(self, vals_list):
        prepared = []
        for vals in vals_list:
            vals = dict(vals)
            if vals.get("product_id") and not vals.get("product_tmpl_id"):
                product = self.env["product.product"].browse(vals["product_id"])
                vals["product_tmpl_id"] = product.product_tmpl_id.id
            component = self.env["smart.component"].browse(vals["component_id"]) if vals.get("component_id") else False
            if component and component.use_unit_tracking and vals.get("unit_ids"):
                vals["quantity"] = float(self._m2m_command_length(vals["unit_ids"]))
            prepared.append(vals)
        lines = super().create(prepared)
        lines.mapped("component_id")._invalidate_stock_overview()
        return lines

    def write(self, vals):
        if self.filtered("is_consumed") and any(
            key in vals for key in ("component_id", "quantity", "unit_ids")
        ):
            raise UserError(_("Issued component lines cannot be modified."))
        if self.filtered("issue_line_id") and any(
            key in vals for key in ("component_id", "quantity", "unit_ids")
        ):
            raise UserError(_("Component lines on a draft issue cannot be modified. Cancel or confirm the issue first."))
        if "unit_ids" in vals and not self.env.context.get("smart_skip_unit_qty_sync"):
            if len(self) == 1:
                vals = self._sync_quantity_from_units_vals(vals, self.unit_ids)
            else:
                for line in self.filtered(lambda l: l.component_id.use_unit_tracking and not l.is_consumed):
                    line_vals = self._sync_quantity_from_units_vals(dict(vals), line.unit_ids)
                    super(SmartProductComponentLine, line).write(line_vals)
                return True
        components = self.mapped("component_id")
        res = super().write(vals)
        (components | self.mapped("component_id"))._invalidate_stock_overview()
        return res

    def unlink(self):
        blocked = self.filtered(lambda line: line.issue_line_id and line.issue_line_id.issue_id.state == "draft")
        if blocked:
            raise UserError(
                _("Remove these lines from draft issue %(name)s before deleting them.")
                % {"name": blocked[0].issue_line_id.issue_id.name}
            )
        components = self.mapped("component_id")
        for line in self.filtered("is_consumed"):
            line._reverse_consume()
        res = super().unlink()
        components._invalidate_stock_overview()
        return res

    def _reverse_consume(self):
        self.ensure_one()
        if self.usage_id and self.usage_id.unit_ids:
            self.component_id.restore_units(self.usage_id.unit_ids, usage=self.usage_id)
        else:
            self.component_id.qty_on_hand += self.quantity
            if self.usage_id:
                self.usage_id.sudo().unlink()
        self.write({"is_consumed": False, "usage_id": False, "issue_line_id": False})

    @api.model
    def _planned_lines_domain(self):
        return [
            ("is_consumed", "=", False),
            ("issue_line_id", "=", False),
        ]
