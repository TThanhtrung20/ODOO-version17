import math

from odoo import _, api, fields, models
from odoo.exceptions import UserError


class SmartComponent(models.Model):
    _name = "smart.component"
    _inherit = ["smart.warehouse.mixin"]
    _description = "Component"
    _order = "warehouse_id, category_id, name"

    name = fields.Char(string="Component Name", required=True, translate=True)
    code = fields.Char(
        string="Internal Reference",
        help="Optional internal code for the component line (not the per-unit serial).",
    )
    category_id = fields.Many2one(
        "smart.component.category",
        string="Component Category",
        ondelete="restrict",
        index=True,
    )
    category_complete_name = fields.Char(related="category_id.complete_name", string="Category")
    use_unit_tracking = fields.Boolean(
        string="Track by Unit Code",
        default=True,
        help="Track each physical item with its own code (e.g. 15 water sensors = 15 unit codes).",
    )
    unit_ids = fields.One2many("smart.component.unit", "component_id", string="Units")
    unit_count = fields.Integer(compute="_compute_unit_stats")
    unit_in_stock_count = fields.Integer(compute="_compute_unit_stats", string="Units In Stock")
    unit_used_count = fields.Integer(compute="_compute_unit_stats", string="Units In Use")
    qty_on_hand = fields.Float(
        string="Quantity On Hand",
        default=0,
        help="Bulk quantity when not using unit-code tracking.",
    )
    qty_per_package = fields.Float(
        string="Qty per Package",
        default=1,
        help="Quantity in each package. Used to calculate remaining packages.",
    )
    package_count = fields.Integer(
        string="Packages Left",
        compute="_compute_package_count",
        store=True,
        readonly=False,
    )
    uom = fields.Char(string="Unit of Measure", default="pcs", translate=True)
    note = fields.Text(string="Notes", translate=True)
    active = fields.Boolean(default=True)
    usage_ids = fields.One2many("smart.component.usage", "component_id", string="Usage History")
    usage_count = fields.Integer(compute="_compute_usage_count")

    _sql_constraints = [
        (
            "component_code_warehouse_unique",
            "unique(code, warehouse_id)",
            "Component internal reference must be unique per warehouse.",
        ),
    ]

    @api.model
    def _smart_inventory_assign_warehouse(self):
        warehouse = self.env["res.users"]._get_smart_inventory_warehouse()
        if not warehouse:
            return
        self.search([("warehouse_id", "=", False)]).write({"warehouse_id": warehouse.id})

    def _available_qty(self):
        self.ensure_one()
        if self.use_unit_tracking:
            return float(self.unit_in_stock_count)
        return self.qty_on_hand

    @api.depends("unit_ids", "unit_ids.state")
    def _compute_unit_stats(self):
        for component in self:
            units = component.unit_ids
            component.unit_count = len(units)
            component.unit_in_stock_count = len(units.filtered(lambda u: u.state == "in_stock"))
            component.unit_used_count = len(units.filtered(lambda u: u.state == "used"))

    @api.depends("usage_ids")
    def _compute_usage_count(self):
        for component in self:
            component.usage_count = len(component.usage_ids)

    @api.depends("qty_on_hand", "qty_per_package", "use_unit_tracking", "unit_in_stock_count")
    def _compute_package_count(self):
        for component in self:
            qty = component._available_qty()
            if component.qty_per_package > 0:
                component.package_count = (
                    math.ceil(qty / component.qty_per_package) if qty > 0 else 0
                )

    def action_view_usage(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Usage History"),
            "res_model": "smart.component.usage",
            "view_mode": "list",
            "domain": [("component_id", "=", self.id)],
            "context": {"default_component_id": self.id},
        }

    def action_view_units(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Units"),
            "res_model": "smart.component.unit",
            "view_mode": "list,form",
            "domain": [("component_id", "=", self.id)],
            "context": {"default_component_id": self.id},
        }

    def consume_units(self, units, product_tmpl=None, product=None, line=None):
        self.ensure_one()
        units = units.filtered(lambda u: u.component_id == self)
        if not units:
            raise UserError(_("No component units selected."))
        unavailable = units.filtered(lambda u: u.state != "in_stock")
        if unavailable:
            codes = ", ".join(unavailable.mapped("unit_code"))
            raise UserError(_("These units are not in stock: %s") % codes)

        for unit in units:
            unit._assign_to_product(product_tmpl, product, line)

        return self.env["smart.component.usage"].sudo().create(
            {
                "component_id": self.id,
                "product_tmpl_id": product_tmpl.id if product_tmpl else False,
                "product_id": product.id if product else False,
                "quantity": len(units),
                "unit_ids": [(6, 0, units.ids)],
                "qty_on_hand_after": self._available_qty(),
                "package_count_after": self.package_count,
            }
        )

    def consume(self, quantity, product_tmpl=None, product=None, unit_ids=None, line=None):
        self.ensure_one()
        if self.use_unit_tracking:
            if not unit_ids:
                raise UserError(
                    _("%(name)s uses unit tracking. Select specific unit codes when picking.")
                    % {"name": self.name}
                )
            return self.consume_units(unit_ids, product_tmpl=product_tmpl, product=product, line=line)

        if quantity <= 0:
            raise UserError(_("Component quantity must be greater than zero."))
        available = self._available_qty()
        if available < quantity:
            raise UserError(
                _("%(name)s: not enough stock (available %(qty)s, need %(need)s).")
                % {"name": self.name, "qty": available, "need": quantity}
            )

        packages_used = 0
        if self.qty_per_package > 0:
            packages_used = math.ceil(quantity / self.qty_per_package)

        self.qty_on_hand -= quantity

        return self.env["smart.component.usage"].sudo().create(
            {
                "component_id": self.id,
                "product_tmpl_id": product_tmpl.id if product_tmpl else False,
                "product_id": product.id if product else False,
                "quantity": quantity,
                "package_count": packages_used,
                "qty_on_hand_after": self._available_qty(),
                "package_count_after": self.package_count,
            }
        )

    @api.model
    def _smart_inventory_init_unit_tracking(self):
        """Keep legacy components on bulk quantity until units are registered."""
        self.search([("unit_ids", "=", False)]).write({"use_unit_tracking": False})

    def restore_units(self, units, usage=None):
        self.ensure_one()
        units._return_to_stock()
        if usage:
            usage.sudo().unlink()

    def restore(self, quantity, usage=None):
        self.ensure_one()
        if usage and usage.unit_ids:
            self.restore_units(usage.unit_ids, usage=usage)
            return
        self.qty_on_hand += quantity
        if usage:
            usage.unlink()

    def receive_stock(self, quantity=0.0, unit_codes=None, warehouse=None, origin=None):
        """Increase component stock (bulk qty or new unit codes)."""
        self.ensure_one()
        if warehouse and (not self.warehouse_id or warehouse.id != self.warehouse_id.id):
            self.warehouse_id = warehouse

        Unit = self.env["smart.component.unit"]
        if self.use_unit_tracking:
            codes = unit_codes or []
            if not codes:
                raise UserError(
                    _("%(name)s is tracked by unit code. Enter at least one unit code.")
                    % {"name": self.name}
                )
            existing = Unit.search(
                [("component_id", "=", self.id), ("unit_code", "in", codes)]
            )
            if existing:
                dup = ", ".join(existing.mapped("unit_code"))
                raise UserError(_("These unit codes already exist: %s") % dup)
            units = Unit.create(
                [
                    {
                        "component_id": self.id,
                        "unit_code": code,
                        "state": "in_stock",
                    }
                    for code in codes
                ]
            )
            return units

        qty = quantity or 0.0
        if qty <= 0:
            raise UserError(_("Received quantity must be greater than zero."))
        self.qty_on_hand += qty
        return Unit

    def action_receive_stock(self):
        self.ensure_one()
        warehouse = self.warehouse_id or self.env["res.users"]._get_smart_inventory_warehouse()
        return {
            "type": "ir.actions.act_window",
            "name": _("Receive Component"),
            "res_model": "smart.component.receipt",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_component_id": self.id,
                "default_warehouse_id": warehouse.id if warehouse else False,
                "default_quantity": 1.0,
            },
        }
