from odoo import api, fields, models


class ResUsers(models.Model):
    _inherit = "res.users"

    smart_pr_can_dept_approve = fields.Boolean(
        string="Approve department requests",
        compute="_compute_smart_procurement_roles",
        inverse="_inverse_smart_pr_can_dept_approve",
        help="Shows Dept. Approve when a request is Submitted.",
    )
    smart_pr_can_director_approve = fields.Boolean(
        string="Approve equipment (board)",
        compute="_compute_smart_procurement_roles",
        inverse="_inverse_smart_pr_can_director_approve",
        help="Shows Director Approve for equipment/asset requests.",
    )
    smart_pr_can_purchasing_approve = fields.Boolean(
        string="Approve purchasing & create PO",
        compute="_compute_smart_procurement_roles",
        inverse="_inverse_smart_pr_can_purchasing_approve",
        help="Final approval and Create PO on purchase requests.",
    )
    smart_pr_warehouse_operator = fields.Boolean(
        string="Smart warehouse operator",
        compute="_compute_smart_procurement_roles",
        inverse="_inverse_smart_pr_warehouse_operator",
        help="Inbound receipts, production pick lists, component receipts.",
    )

    def _smart_pr_group(self, xmlid):
        return self.env.ref(f"smart_procurement.{xmlid}", raise_if_not_found=False)

    @api.depends("groups_id")
    def _compute_smart_procurement_roles(self):
        dept = self._smart_pr_group("group_smart_dept_manager")
        director = self._smart_pr_group("group_smart_director")
        purchaser = self._smart_pr_group("group_smart_purchaser")
        warehouse = self._smart_pr_group("group_smart_warehouse")
        for user in self:
            has_director = director and director in user.groups_id
            has_dept = dept and dept in user.groups_id
            user.smart_pr_can_director_approve = bool(has_director)
            user.smart_pr_can_dept_approve = bool(has_dept or has_director)
            user.smart_pr_can_purchasing_approve = bool(
                purchaser and purchaser in user.groups_id
            )
            user.smart_pr_warehouse_operator = bool(
                warehouse and warehouse in user.groups_id
            )

    def _smart_pr_set_groups(self, groups_to_add, groups_to_remove):
        for user in self:
            commands = [(3, group.id) for group in groups_to_remove if group]
            commands += [(4, group.id) for group in groups_to_add if group]
            if commands:
                user.write({"groups_id": commands})

    def _inverse_smart_pr_can_dept_approve(self):
        dept = self._smart_pr_group("group_smart_dept_manager")
        director = self._smart_pr_group("group_smart_director")
        for user in self:
            if user.smart_pr_can_dept_approve:
                if director and director in user.groups_id:
                    continue
                user._smart_pr_set_groups([dept], [])
            else:
                user._smart_pr_set_groups([], [dept, director])

    def _inverse_smart_pr_can_director_approve(self):
        dept = self._smart_pr_group("group_smart_dept_manager")
        director = self._smart_pr_group("group_smart_director")
        for user in self:
            if user.smart_pr_can_director_approve:
                user._smart_pr_set_groups([director], [dept] if dept else [])
            elif director and director in user.groups_id:
                user._smart_pr_set_groups([], [director])

    def _inverse_smart_pr_can_purchasing_approve(self):
        purchaser = self._smart_pr_group("group_smart_purchaser")
        for user in self:
            if user.smart_pr_can_purchasing_approve:
                user._smart_pr_set_groups([purchaser], [])
            else:
                user._smart_pr_set_groups([], [purchaser])

    def _inverse_smart_pr_warehouse_operator(self):
        warehouse = self._smart_pr_group("group_smart_warehouse")
        for user in self:
            if user.smart_pr_warehouse_operator:
                user._smart_pr_set_groups([warehouse], [])
            else:
                user._smart_pr_set_groups([], [warehouse])
