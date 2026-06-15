from odoo import _, api, fields, models


class SmartComponentIssue(models.Model):
    _inherit = "smart.component.issue"

    production_id = fields.Many2one(
        "mrp.production",
        string="Manufacturing Order",
        ondelete="set null",
        check_company=True,
        copy=False,
        index=True,
    )

    @api.onchange("production_id")
    def _onchange_production_id(self):
        if not self.production_id:
            return
        mo = self.production_id
        self.issue_type = "production"
        self.production_reference = mo.name
        self.product_id = mo.product_id
        self.product_tmpl_id = mo.product_tmpl_id
        if mo.picking_type_id and mo.picking_type_id.warehouse_id:
            self.warehouse_id = mo.picking_type_id.warehouse_id
        self.origin = mo.name

        bom_product = mo.product_id or mo.product_tmpl_id.product_variant_id
        if not bom_product:
            return
        bom_lines = bom_product.smart_component_line_ids
        if not bom_lines:
            return

        line_vals = []
        for comp_line in bom_lines:
            if comp_line.component_id.use_unit_tracking and not comp_line.unit_ids:
                continue
            qty = comp_line.quantity * mo.product_qty
            line_vals.append(
                (
                    0,
                    0,
                    {
                        "component_id": comp_line.component_id.id,
                        "quantity": qty,
                        "unit_codes_text": (
                            "\n".join(comp_line.unit_ids.mapped("unit_code"))
                            if comp_line.component_id.use_unit_tracking
                            else False
                        ),
                        "product_tmpl_id": comp_line.product_tmpl_id.id,
                        "product_id": comp_line.product_id.id if comp_line.product_id else False,
                    },
                )
            )
        if line_vals:
            self.line_ids = [(5, 0, 0)] + line_vals

    def action_confirm_picked_lines(self):
        res = super().action_confirm_picked_lines()
        for issue in self.filtered("production_id"):
            issue._notify_production_pick()
        return res

    def action_confirm(self):
        res = super().action_confirm()
        for issue in self.filtered("production_id"):
            issue._notify_production_pick()
        return res

    def _notify_production_pick(self):
        self.ensure_one()
        mo = self.production_id
        if not mo:
            return
        picked = len(self.line_ids.filtered("usage_id"))
        total = len(self.line_ids)
        body = _(
            "Smart components picked on %(issue)s: %(picked)s/%(total)s lines "
            "(status: %(state)s).",
            issue=self.name,
            picked=picked,
            total=total,
            state=dict(self._fields["state"].selection).get(self.state, self.state),
        )
        if hasattr(mo, "message_post"):
            mo.message_post(body=body, message_type="notification", subtype_xmlid="mail.mt_note")

    def action_load_from_mo(self):
        for issue in self.filtered("production_id"):
            issue._onchange_production_id()
        return True
