from odoo import _, api, fields, models


class SmartComponentCategory(models.Model):
    _name = "smart.component.category"
    _description = "Component Category"
    _order = "sequence, name"
    _parent_name = "parent_id"
    _parent_store = True
    _rec_name = "complete_name"

    name = fields.Char(string="Category Name", required=True, translate=True)
    complete_name = fields.Char(compute="_compute_complete_name", store=True, recursive=True)
    code = fields.Char(
        string="Category Code",
        help="Short code for filtering, e.g. VS, ELEC",
    )
    parent_id = fields.Many2one(
        "smart.component.category",
        string="Parent Category",
        ondelete="restrict",
        index=True,
    )
    parent_path = fields.Char(index=True, unaccent=False)
    child_ids = fields.One2many("smart.component.category", "parent_id", string="Child Categories")
    sequence = fields.Integer(default=10)
    description = fields.Text(string="Description", translate=True)
    active = fields.Boolean(default=True)
    color = fields.Integer(string="Color")
    component_ids = fields.One2many("smart.component", "category_id", string="Components")
    component_count = fields.Integer(compute="_compute_component_count")
    qty_on_hand_total = fields.Float(
        string="Total On Hand",
        compute="_compute_component_count",
        help="Total quantity on hand for all components in this category.",
    )

    _sql_constraints = [
        (
            "code_unique",
            "unique(code)",
            "Component category code must be unique.",
        ),
    ]

    @api.depends("name", "parent_id.complete_name")
    def _compute_complete_name(self):
        for category in self:
            if category.parent_id:
                category.complete_name = f"{category.parent_id.complete_name} / {category.name}"
            else:
                category.complete_name = category.name

    @api.depends("component_ids", "component_ids.qty_on_hand", "child_ids.component_ids")
    def _compute_component_count(self):
        for category in self:
            components = category.component_ids
            if category.child_ids:
                components |= category.child_ids.mapped("component_ids")
            category.component_count = len(components)
            category.qty_on_hand_total = sum(components.mapped("qty_on_hand"))

    def action_view_components(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": self.name,
            "res_model": "smart.component",
            "view_mode": "tree,form,kanban",
            "domain": [("category_id", "child_of", self.id)],
            "context": {"default_category_id": self.id},
        }
