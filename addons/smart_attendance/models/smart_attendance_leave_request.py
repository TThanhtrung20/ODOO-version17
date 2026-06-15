import calendar

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class SmartAttendanceLeaveRequest(models.Model):
    _name = "smart.attendance.leave.request"
    _description = "Attendance leave / late / early leave request"

    _SINGLE_DAY_TYPES = ("late", "early_leave")
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date_from desc, id desc"

    name = fields.Char(string="Reference", readonly=True, copy=False, default="/")
    employee_id = fields.Many2one(
        "hr.employee",
        string="Employee",
        required=True,
        default=lambda self: self.env.user._get_smart_attendance_employee(),
        tracking=True,
    )
    company_id = fields.Many2one(
        related="employee_id.company_id",
        store=True,
        readonly=True,
    )
    department_id = fields.Many2one(
        related="employee_id.department_id",
        store=True,
        readonly=True,
    )
    request_type = fields.Selection(
        selection=[
            ("monthly_paid", "Monthly paid leave"),
            ("paid_leave", "Paid leave"),
            ("unpaid_leave", "Unpaid leave"),
            ("late", "Late arrival"),
            ("early_leave", "Early leave"),
        ],
        string="Type",
        required=True,
        default="monthly_paid",
        tracking=True,
    )
    date_from = fields.Date(
        required=True,
        tracking=True,
        default=lambda self: fields.Date.context_today(self),
    )
    date_to = fields.Date(
        required=True,
        tracking=True,
        default=lambda self: fields.Date.context_today(self),
    )
    days_count = fields.Float(
        string="Days",
        compute="_compute_days_count",
        store=True,
        readonly=True,
    )
    late_minutes = fields.Integer(
        string="Late by (minutes)",
        help="Extra tolerance granted on approved late requests.",
    )
    expected_arrival = fields.Float(
        string="Expected arrival",
        help="Planned check-in time (e.g. 8.5 = 08:30).",
    )
    early_leave_minutes = fields.Integer(
        string="Leave early by (minutes)",
        help="Extra minutes before scheduled end granted on approved early leave requests.",
    )
    expected_departure = fields.Float(
        string="Expected departure",
        help="Planned check-out time (e.g. 16.5 = 16:30).",
    )
    reason = fields.Text(required=True, tracking=True)
    state = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("submitted", "Submitted"),
            ("approved", "Approved"),
            ("refused", "Refused"),
        ],
        default="draft",
        tracking=True,
        copy=False,
    )
    approver_id = fields.Many2one("res.users", readonly=True, copy=False)
    approval_date = fields.Datetime(readonly=True, copy=False)

    @api.depends("date_from", "date_to", "request_type")
    def _compute_days_count(self):
        for request in self:
            if request.request_type in self._SINGLE_DAY_TYPES or not request.date_from or not request.date_to:
                request.days_count = 0.0
            else:
                request.days_count = (request.date_to - request.date_from).days + 1

    @api.onchange("request_type", "date_from")
    def _onchange_request_type_dates(self):
        if self.request_type in self._SINGLE_DAY_TYPES and self.date_from:
            self.date_to = self.date_from

    @api.constrains("date_from", "date_to", "request_type", "late_minutes", "expected_arrival", "early_leave_minutes", "expected_departure")
    def _check_dates(self):
        for request in self:
            if request.date_to < request.date_from:
                raise ValidationError(_("End date must be on or after start date."))
            if request.request_type in self._SINGLE_DAY_TYPES and request.date_from != request.date_to:
                raise ValidationError(_("Late arrival and early leave requests must be for a single day."))
            if request.request_type == "late" and not request.late_minutes and not request.expected_arrival:
                raise ValidationError(_("Enter late minutes or expected arrival time."))
            if request.request_type == "early_leave" and not request.early_leave_minutes and not request.expected_departure:
                raise ValidationError(_("Enter early leave minutes or expected departure time."))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "/") == "/":
                vals["name"] = self.env["ir.sequence"].next_by_code(
                    "smart.attendance.leave.request"
                ) or "/"
        return super().create(vals_list)

    def write(self, vals):
        if not self.env.su and not self.env.user.has_group("smart_attendance.group_smart_attendance_officer"):
            for request in self:
                if request.employee_id.user_id != self.env.user:
                    raise UserError(_("You can only manage your own requests."))
                if request.state != "draft":
                    raise UserError(_("You can only edit requests in draft."))
        return super().write(vals)

    def unlink(self):
        if not self.env.su:
            for request in self:
                if request.state != "draft":
                    raise UserError(_("Only draft requests can be deleted."))
                if (
                    request.employee_id.user_id != self.env.user
                    and not self.env.user.has_group("smart_attendance.group_smart_attendance_officer")
                ):
                    raise UserError(_("You can only delete your own requests."))
        return super().unlink()

    def _check_can_edit_own(self):
        user = self.env.user
        for request in self:
            if request.employee_id.user_id != user and not user.has_group(
                "smart_attendance.group_smart_attendance_officer"
            ) and not user.has_group(
                "smart_attendance.group_smart_attendance_manager"
            ):
                raise UserError(_("You can only manage your own requests."))

    def _check_approver(self):
        user = self.env.user
        if not user.has_group("smart_attendance.group_smart_attendance_officer"):
            raise UserError(_("Only attendance officers can approve requests."))

    def action_submit(self):
        self._check_can_edit_own()
        for request in self:
            if request.state != "draft":
                continue
            if request.request_type == "monthly_paid":
                used = self._monthly_paid_days_used(
                    request.employee_id, request.date_from, exclude_ids=request.ids
                )
                quota = request.employee_id.company_id.smart_attendance_config().monthly_paid_leave_days
                balance = max(0.0, quota - used)
                if request.days_count > balance:
                    raise UserError(
                        _(
                            "Not enough monthly paid leave balance. "
                            "Remaining: %(bal)s day(s), requested: %(req)s.",
                            bal=balance,
                            req=request.days_count,
                        )
                    )
            request.state = "submitted"
        return True

    def action_approve(self):
        self._check_approver()
        for request in self:
            if request.state not in ("submitted", "draft"):
                continue
            if request.request_type == "monthly_paid":
                used = self._monthly_paid_days_used(
                    request.employee_id, request.date_from, exclude_ids=request.ids
                )
                quota = request.employee_id.company_id.smart_attendance_config().monthly_paid_leave_days
                balance = max(0.0, quota - used)
                if request.days_count > balance:
                    raise UserError(
                        _(
                            "Cannot approve: monthly paid leave balance is only %(bal)s day(s).",
                            bal=balance,
                        )
                    )
            request.write({
                "state": "approved",
                "approver_id": self.env.user.id,
                "approval_date": fields.Datetime.now(),
            })
        return True

    def action_refuse(self):
        self._check_approver()
        self.filtered(lambda r: r.state == "submitted").write({
            "state": "refused",
            "approver_id": self.env.user.id,
            "approval_date": fields.Datetime.now(),
        })
        return True

    def action_reset_draft(self):
        self._check_approver()
        self.write({"state": "draft", "approver_id": False, "approval_date": False})
        return True

    @api.model
    def _approved_for_employee_on_date(self, employee, check_date):
        return self.search([
            ("employee_id", "=", employee.id),
            ("state", "=", "approved"),
            ("date_from", "<=", check_date),
            ("date_to", ">=", check_date),
        ])

    @api.model
    def _monthly_paid_days_used(self, employee, ref_date=None, exclude_ids=None):
        ref_date = ref_date or fields.Date.context_today(self)
        month_start = ref_date.replace(day=1)
        last_day = calendar.monthrange(ref_date.year, ref_date.month)[1]
        month_end = ref_date.replace(day=last_day)
        domain = [
            ("employee_id", "=", employee.id),
            ("request_type", "=", "monthly_paid"),
            ("state", "in", ("submitted", "approved")),
            ("date_from", ">=", month_start),
            ("date_from", "<=", month_end),
        ]
        if exclude_ids:
            domain.append(("id", "not in", exclude_ids))
        return sum(self.search(domain).mapped("days_count"))

    @api.model
    def _approved_late_minutes(self, employee, check_date):
        late_req = self._approved_for_employee_on_date(employee, check_date).filtered(
            lambda r: r.request_type == "late"
        )[:1]
        if not late_req:
            return 0
        if late_req.late_minutes:
            return late_req.late_minutes
        if late_req.expected_arrival:
            config = employee.company_id.smart_attendance_config()
            work_line = config.get_work_day_line(check_date.weekday())
            if work_line and work_line.is_work_day:
                start_minutes = config._minutes_since_midnight(
                    config._float_to_time(work_line.hour_from)
                )
                hours = int(late_req.expected_arrival)
                mins = int(round((late_req.expected_arrival - hours) * 60))
                arrival_minutes = hours * 60 + mins
                return max(0, arrival_minutes - start_minutes)
        return 0

    @api.model
    def _approved_early_leave_minutes(self, employee, check_date):
        early_req = self._approved_for_employee_on_date(employee, check_date).filtered(
            lambda r: r.request_type == "early_leave"
        )[:1]
        if not early_req:
            return 0
        if early_req.early_leave_minutes:
            return early_req.early_leave_minutes
        if early_req.expected_departure:
            config = employee.company_id.smart_attendance_config()
            work_line = config.get_work_day_line(check_date.weekday())
            if work_line and work_line.is_work_day:
                end_minutes = config._minutes_since_midnight(
                    config._float_to_time(work_line.hour_to)
                )
                hours = int(early_req.expected_departure)
                mins = int(round((early_req.expected_departure - hours) * 60))
                departure_minutes = hours * 60 + mins
                return max(0, end_minutes - departure_minutes)
        return 0

    @api.model
    def _has_approved_leave_day(self, employee, check_date):
        return bool(
            self._approved_for_employee_on_date(employee, check_date).filtered(
                lambda r: r.request_type in ("monthly_paid", "paid_leave", "unpaid_leave")
            )
        )
