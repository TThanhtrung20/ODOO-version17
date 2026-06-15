import pytz
from dateutil.relativedelta import relativedelta

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError
from odoo.tools import float_round


class HrEmployee(models.Model):
    _inherit = "hr.employee"

    attendance_manager_id = fields.Many2one(
        "res.users",
        string="Attendance Manager",
        domain="[('share', '=', False)]",
        groups="smart_attendance.group_smart_attendance_officer",
        help="User who can correct this employee's check-in/out on the attendance form.",
        tracking=True,
    )
    attendance_shift_policy = fields.Selection(
        selection=[
            ("standard", "Standard 8h/day"),
            ("guard_24h", "Security 24h"),
        ],
        string="Attendance policy",
        default="standard",
        required=True,
        tracking=True,
        help="Standard staff are paid up to the configured daily hours; extra time is tracked as overtime. Security 24h staff are paid by their full shift duration.",
    )
    attendance_admin_user = fields.Boolean(
        string="Attendance administrator",
        compute="_compute_attendance_admin_user",
        inverse="_inverse_attendance_admin_user",
        groups="smart_attendance.group_smart_attendance_manager",
        help="The linked user can open the Attendance app, manage all records, and edit times.",
    )

    @api.model
    def _attendance_admin_group(self):
        return self.env.ref("smart_attendance.group_smart_attendance_manager")

    @api.depends("user_id", "user_id.groups_id")
    def _compute_attendance_admin_user(self):
        admin_group = self._attendance_admin_group()
        for employee in self:
            user = employee.user_id
            employee.attendance_admin_user = bool(
                user and admin_group in user.groups_id
            )

    def _inverse_attendance_admin_user(self):
        if not self.env.user.has_group(
            "smart_attendance.group_smart_attendance_manager"
        ):
            raise AccessError(_("Only attendance administrators can change this."))
        admin_group = self._attendance_admin_group()
        root = self.env.ref("base.user_root")
        admin = self.env.ref("base.user_admin")
        for employee in self:
            user = employee.user_id
            if not user:
                raise UserError(
                    _(
                        "Employee %(name)s has no linked user. "
                        "Set the User field before granting attendance rights.",
                        name=employee.name,
                    )
                )
            if employee.attendance_admin_user:
                user.write({"groups_id": [(4, admin_group.id)]})
            elif user not in (root, admin):
                user.write({"groups_id": [(3, admin_group.id)]})

    def action_grant_attendance_admin(self):
        self._check_attendance_admin_grant_access()
        for employee in self:
            if not employee.user_id:
                raise UserError(
                    _("Link a user to %(name)s first.", name=employee.name)
                )
            employee.attendance_admin_user = True
        return self._notify_attendance_rights_changed(granted=True)

    def action_revoke_attendance_admin(self):
        self._check_attendance_admin_grant_access()
        self.attendance_admin_user = False
        return self._notify_attendance_rights_changed(granted=False)

    def _check_attendance_admin_grant_access(self):
        if not self.env.user.has_group(
            "smart_attendance.group_smart_attendance_manager"
        ):
            raise AccessError(_("Only attendance administrators can grant this right."))

    def _notify_attendance_rights_changed(self, granted):
        names = ", ".join(
            f"{e.name} ({e.user_id.login})" for e in self if e.user_id
        )
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Attendance rights updated"),
                "message": (
                    _("Granted attendance administration to: %(names)s", names=names)
                    if granted
                    else _("Revoked attendance administration from: %(names)s", names=names)
                ),
                "type": "success",
                "sticky": False,
            },
        }
    attendance_ids = fields.One2many(
        "smart.hr.attendance",
        "employee_id",
        groups="smart_attendance.group_smart_attendance_officer,hr.group_hr_user",
    )
    last_attendance_id = fields.Many2one(
        "smart.hr.attendance",
        compute="_compute_last_attendance_id",
        store=True,
        groups="smart_attendance.group_smart_attendance_officer,hr.group_hr_user",
    )
    last_check_in = fields.Datetime(
        related="last_attendance_id.check_in",
        store=True,
        groups="smart_attendance.group_smart_attendance_officer,hr.group_hr_user",
    )
    last_check_out = fields.Datetime(
        related="last_attendance_id.check_out",
        store=True,
        groups="smart_attendance.group_smart_attendance_officer,hr.group_hr_user",
    )
    attendance_state = fields.Selection(
        selection=[
            ("checked_out", "Checked out"),
            ("checked_in", "Checked in"),
        ],
        compute="_compute_attendance_state",
        groups="smart_attendance.group_smart_attendance_officer,hr.group_hr_user",
    )
    hours_last_month = fields.Float(
        compute="_compute_hours_last_month",
        groups="smart_attendance.group_smart_attendance_officer,hr.group_hr_user",
    )
    hours_today = fields.Float(
        compute="_compute_hours_today",
        groups="smart_attendance.group_smart_attendance_officer,hr.group_hr_user",
    )
    hours_previously_today = fields.Float(
        compute="_compute_hours_today",
        groups="smart_attendance.group_smart_attendance_officer,hr.group_hr_user",
    )
    last_attendance_worked_hours = fields.Float(
        compute="_compute_hours_today",
        groups="smart_attendance.group_smart_attendance_officer,hr.group_hr_user",
    )

    @api.depends("attendance_ids")
    def _compute_last_attendance_id(self):
        Attendance = self.env["smart.hr.attendance"]
        for employee in self:
            employee.last_attendance_id = Attendance.search(
                [("employee_id", "=", employee.id)],
                order="check_in desc",
                limit=1,
            )

    @api.depends("last_attendance_id.check_in", "last_attendance_id.check_out")
    def _compute_attendance_state(self):
        for employee in self:
            att = employee.last_attendance_id.sudo()
            employee.attendance_state = (
                "checked_in" if att and not att.check_out else "checked_out"
            )

    def _compute_hours_last_month(self):
        now = fields.Datetime.now()
        now_utc = pytz.utc.localize(now)
        for employee in self:
            tz = pytz.timezone(employee.tz or "UTC")
            now_tz = now_utc.astimezone(tz)
            start_tz = now_tz.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            start_naive = start_tz.astimezone(pytz.utc).replace(tzinfo=None)
            end_naive = now_tz.astimezone(pytz.utc).replace(tzinfo=None)
            hours = sum(
                att.worked_hours or 0
                for att in employee.attendance_ids.filtered(
                    lambda att: att.check_in >= start_naive
                    and att.check_out
                    and att.check_out <= end_naive
                )
            )
            employee.hours_last_month = float_round(hours, 2)

    def _compute_hours_today(self):
        now = fields.Datetime.now()
        now_utc = pytz.utc.localize(now)
        for employee in self:
            tz = pytz.timezone(employee.tz or "UTC")
            now_tz = now_utc.astimezone(tz)
            start_tz = now_tz + relativedelta(hour=0, minute=0, second=0, microsecond=0)
            start_naive = start_tz.astimezone(pytz.utc).replace(tzinfo=None)
            attendances = self.env["smart.hr.attendance"].search([
                ("employee_id", "=", employee.id),
                ("check_in", "<=", now),
                "|",
                ("check_out", ">=", start_naive),
                ("check_out", "=", False),
            ], order="check_in asc")
            worked_hours = 0.0
            hours_previously_today = 0.0
            attendance_worked_hours = 0.0
            for attendance in attendances:
                delta = (attendance.check_out or now) - max(attendance.check_in, start_naive)
                attendance_worked_hours = delta.total_seconds() / 3600.0
                worked_hours += attendance_worked_hours
                hours_previously_today += attendance_worked_hours
            employee.last_attendance_worked_hours = attendance_worked_hours
            employee.hours_previously_today = hours_previously_today - attendance_worked_hours
            employee.hours_today = worked_hours

    def _attendance_action_change(self, geo_information=None):
        self.ensure_one()
        user = self.env.user
        if self.user_id and self.user_id != user and self.attendance_manager_id != user:
            if not user.has_group("smart_attendance.group_smart_attendance_officer"):
                raise UserError(_("You cannot change attendance for this employee."))

        action_date = fields.Datetime.to_datetime(
            self.env.context.get("smart_attendance_action_date")
        ) or fields.Datetime.now()
        config = self.company_id.smart_attendance_config()
        schedule_warning = False
        Attendance = self.env["smart.hr.attendance"].sudo()
        geo = dict(geo_information or {})
        mode = geo.pop("mode", "manual")
        geo_write = {f"in_{key}": val for key, val in geo.items() if key in (
            "latitude", "longitude", "ip_address", "browser",
        )}
        geo_write_out = {f"out_{key}": val for key, val in geo.items() if key in (
            "latitude", "longitude", "ip_address", "browser",
        )}

        open_attendance = Attendance.search([
            ("employee_id", "=", self.id),
            ("check_out", "=", False),
        ], order="check_in desc", limit=1)

        if open_attendance:
            schedule_warning = config.validate_check_out(self, action_date)
            open_attendance.write({
                "check_out": action_date,
                "out_mode": mode,
                **geo_write_out,
            })
            if schedule_warning:
                open_attendance.message_post(
                    body=schedule_warning,
                    message_type="notification",
                    subtype_xmlid="mail.mt_note",
                )
            return open_attendance

        last_closed = Attendance.search([
            ("employee_id", "=", self.id),
            ("check_out", "!=", False),
        ], order="check_in desc", limit=1)
        if last_closed and last_closed.check_in <= action_date < last_closed.check_out:
            raise UserError(
                _(
                    "You already have an attendance from %(start)s to %(end)s. "
                    "Use Check out to close it, or contact HR if the end time is wrong.",
                    start=last_closed.check_in,
                    end=last_closed.check_out,
                )
            )

        schedule_warning = config.validate_check_in(self, action_date)
        attendance = Attendance.create({
            "employee_id": self.id,
            "check_in": action_date,
            "in_mode": mode,
            **geo_write,
        })
        if schedule_warning:
            attendance.message_post(
                body=schedule_warning,
                message_type="notification",
                subtype_xmlid="mail.mt_note",
            )
        return attendance

    def action_archive(self):
        res = super().action_archive()
        self.env["smart.hr.attendance"].sudo().search([
            ("employee_id", "in", self.ids),
            ("check_out", "=", False),
        ]).write({"check_out": fields.Datetime.now()})
        return res

    def write(self, vals):
        if "attendance_manager_id" in vals:
            new_id = vals["attendance_manager_id"]
            user = self.env.user
            is_admin = user.has_group("smart_attendance.group_smart_attendance_manager")
            is_officer = user.has_group("smart_attendance.group_smart_attendance_officer")
            if not is_admin:
                if not is_officer:
                    raise AccessError(_("You are not allowed to change the attendance manager."))
                if new_id and new_id != user.id:
                    raise UserError(
                        _(
                            "As attendance officer you can only assign yourself. "
                            "Ask an attendance administrator to assign someone else."
                        )
                    )
        return super().write(vals)

    def action_assign_me_as_attendance_manager(self):
        user = self.env.user
        if not user.has_group("smart_attendance.group_smart_attendance_officer"):
            raise UserError(
                _(
                    "Enable “Officer: Manage attendances” on this user "
                    "(Settings → Users → Smart Attendance)."
                )
            )
        self.write({"attendance_manager_id": user.id})
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Attendance manager assigned"),
                "message": _("You can now edit attendance for: %(names)s", names=", ".join(self.mapped("name"))),
                "type": "success",
                "sticky": False,
            },
        }

    def action_check_in_out(self):
        self.ensure_one()
        self._attendance_action_change({"mode": "manual"})
        return {"type": "ir.actions.client", "tag": "reload"}

    def action_smart_attendance_records(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Attendances"),
            "res_model": "smart.hr.attendance",
            "view_mode": "tree,form",
            "domain": [("employee_id", "=", self.id)],
            "context": {"default_employee_id": self.id},
        }
