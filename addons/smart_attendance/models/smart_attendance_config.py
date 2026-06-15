from datetime import datetime, time

import pytz

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class SmartAttendanceWorkDay(models.Model):
    _name = "smart.attendance.work.day"
    _description = "Work day schedule"
    _order = "dayofweek"

    config_id = fields.Many2one(
        "smart.attendance.config",
        required=True,
        ondelete="cascade",
    )
    company_id = fields.Many2one(
        related="config_id.company_id",
        store=True,
        readonly=True,
    )
    dayofweek = fields.Selection(
        selection=[
            ("0", "Monday"),
            ("1", "Tuesday"),
            ("2", "Wednesday"),
            ("3", "Thursday"),
            ("4", "Friday"),
            ("5", "Saturday"),
            ("6", "Sunday"),
        ],
        required=True,
    )
    is_work_day = fields.Boolean(string="Working day", default=True)
    hour_from = fields.Float(string="Work from", default=8.0)
    hour_to = fields.Float(string="Work to", default=17.0)
    break_minutes = fields.Integer(string="Break (minutes)", default=60)
    break_hour_from = fields.Float(string="Break from", default=12.0)
    break_hour_to = fields.Float(string="Break to", default=13.0)

    @api.constrains("hour_from", "hour_to", "is_work_day", "break_hour_from", "break_hour_to", "break_minutes")
    def _check_hours(self):
        for line in self:
            if line.is_work_day and line.hour_to <= line.hour_from:
                raise ValidationError(
                    _("Work end must be after work start on %(day)s.", day=dict(line._fields["dayofweek"].selection)[line.dayofweek])
                )
            if line.is_work_day and line.break_minutes:
                if line.break_hour_to <= line.break_hour_from:
                    raise ValidationError(_("Break end must be after break start."))
                if line.break_hour_from < line.hour_from or line.break_hour_to > line.hour_to:
                    raise ValidationError(_("Break time must be inside the working hours."))


class SmartAttendanceHoliday(models.Model):
    _name = "smart.attendance.holiday"
    _description = "Public holiday"
    _order = "date_from desc"

    config_id = fields.Many2one(
        "smart.attendance.config",
        required=True,
        ondelete="cascade",
    )
    company_id = fields.Many2one(
        related="config_id.company_id",
        store=True,
        readonly=True,
    )
    name = fields.Char(required=True)
    date_from = fields.Date(required=True)
    date_to = fields.Date(required=True)
    yearly = fields.Boolean(
        string="Yearly recurring",
        help="Same calendar dates every year (e.g. 30/4 – 1/5).",
    )

    @api.constrains("date_from", "date_to")
    def _check_dates(self):
        for holiday in self:
            if holiday.date_to < holiday.date_from:
                raise ValidationError(_("Holiday end date must be on or after the start date."))


class SmartAttendanceConfig(models.Model):
    _name = "smart.attendance.config"
    _description = "Attendance configuration"
    _rec_name = "company_id"

    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
        ondelete="cascade",
    )
    active = fields.Boolean(default=True)

    # General
    work_hours_per_day = fields.Float(
        string="Standard hours / day",
        default=8.0,
        help="Expected paid hours on a full work day (excluding break).",
    )
    schedule_enforcement = fields.Selection(
        selection=[
            ("none", "No enforcement"),
            ("warn", "Warning only (allow check-in)"),
            ("strict", "Strict (block outside rules)"),
        ],
        string="Rule enforcement",
        default="warn",
        required=True,
    )
    block_check_in_on_rest_day = fields.Boolean(
        string="Block check-in on rest days",
        default=False,
    )
    block_check_in_on_holiday = fields.Boolean(
        string="Block check-in on public holidays",
        default=True,
    )

    # Time windows
    late_tolerance_minutes = fields.Integer(
        string="Late tolerance (minutes)",
        default=15,
        help="Check-in after scheduled start + this value is marked late.",
    )
    early_leave_tolerance_minutes = fields.Integer(
        string="Early leave tolerance (minutes)",
        default=15,
    )
    check_in_before_minutes = fields.Integer(
        string="Earliest check-in (minutes before start)",
        default=120,
    )
    check_out_after_minutes = fields.Integer(
        string="Latest check-out (minutes after end)",
        default=240,
    )
    max_hours_per_shift = fields.Float(
        string="Max hours per shift",
        default=16.0,
        help="Used for overtime / long-shift warnings.",
    )

    monthly_paid_leave_days = fields.Float(
        string="Monthly paid leave (days / employee)",
        default=1.0,
        help="Number of paid leave days each employee may use per calendar month (monthly paid leave requests).",
    )

    work_day_ids = fields.One2many(
        "smart.attendance.work.day",
        "config_id",
        string="Weekly schedule",
    )
    holiday_ids = fields.One2many(
        "smart.attendance.holiday",
        "config_id",
        string="Public holidays",
    )

    _sql_constraints = [
        (
            "company_uniq",
            "unique(company_id)",
            "Only one attendance configuration per company.",
        ),
    ]

    @api.model
    def _default_work_day_lines(self):
        defaults = []
        for day, is_work, start, end in (
            ("0", True, 8.0, 17.0),
            ("1", True, 8.0, 17.0),
            ("2", True, 8.0, 17.0),
            ("3", True, 8.0, 17.0),
            ("4", True, 8.0, 17.0),
            ("5", False, 8.0, 12.0),
            ("6", False, 8.0, 12.0),
        ):
            defaults.append((0, 0, {
                "dayofweek": day,
                "is_work_day": is_work,
                "hour_from": start,
                "hour_to": end,
                "break_minutes": 60 if is_work else 0,
                "break_hour_from": 12.0,
                "break_hour_to": 13.0,
            }))
        return defaults

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get("work_day_ids"):
                vals["work_day_ids"] = self._default_work_day_lines()
        return super().create(vals_list)

    @api.model
    def get_config(self, company=None):
        company = company or self.env.company
        config = self.search([("company_id", "=", company.id)], limit=1)
        if not config:
            config = self.create({"company_id": company.id})
        return config

    def _float_to_time(self, hour_float):
        hours = int(hour_float)
        minutes = int(round((hour_float - hours) * 60))
        return time(hours, minutes)

    def _local_dt(self, dt, tz_name):
        if not dt:
            return None
        utc = pytz.utc
        if dt.tzinfo is None:
            dt = utc.localize(dt)
        tz = pytz.timezone(tz_name or "UTC")
        return dt.astimezone(tz)

    def _minutes_since_midnight(self, t):
        return t.hour * 60 + t.minute

    def get_work_day_line(self, weekday, company=None):
        """weekday: 0=Monday (Python weekday)."""
        self.ensure_one()
        return self.work_day_ids.filtered(
            lambda d: d.dayofweek == str(weekday)
        )[:1]

    def is_public_holiday(self, check_date):
        self.ensure_one()
        for holiday in self.holiday_ids:
            if holiday.yearly:
                md = (check_date.month, check_date.day)
                md_from = (holiday.date_from.month, holiday.date_from.day)
                md_to = (holiday.date_to.month, holiday.date_to.day)
                if md_from <= md_to:
                    if md_from <= md <= md_to:
                        return holiday
                elif md >= md_from or md <= md_to:
                    return holiday
            elif holiday.date_from <= check_date <= holiday.date_to:
                return holiday
        return self.env["smart.attendance.holiday"]

    def validate_check_in(self, employee, check_dt=None):
        """Return warning message or raise UserError depending on enforcement."""
        self.ensure_one()
        if self.schedule_enforcement == "none":
            return False

        check_dt = check_dt or fields.Datetime.now()
        tz = employee.tz or self.env.user.tz or "UTC"
        local_dt = self._local_dt(check_dt, tz)
        if not local_dt:
            return False

        check_date = local_dt.date()
        weekday = local_dt.weekday()
        work_line = self.get_work_day_line(weekday)
        holiday = self.is_public_holiday(check_date)
        strict = self.schedule_enforcement == "strict"
        LeaveRequest = self.env["smart.attendance.leave.request"]

        if LeaveRequest._has_approved_leave_day(employee, check_date):
            return False

        if holiday and self.block_check_in_on_holiday:
            msg = _("Today is a public holiday: %(name)s.", name=holiday.name)
            if strict:
                raise UserError(msg)
            return msg

        if not work_line or not work_line.is_work_day:
            if self.block_check_in_on_rest_day:
                msg = _("Today is not a working day according to the attendance schedule.")
                if strict:
                    raise UserError(msg)
                return msg
            return False

        start_t = self._float_to_time(work_line.hour_from)
        end_t = self._float_to_time(work_line.hour_to)
        now_minutes = self._minutes_since_midnight(local_dt.time())
        start_minutes = self._minutes_since_midnight(start_t)
        end_minutes = self._minutes_since_midnight(end_t)

        earliest = start_minutes - self.check_in_before_minutes
        if now_minutes < earliest:
            msg = _(
                "Check-in is too early. Allowed from %(time)s (%(minutes)s minutes before work start).",
                time=start_t.strftime("%H:%M"),
                minutes=self.check_in_before_minutes,
            )
            if strict:
                raise UserError(msg)
            return msg

        latest_checkout = end_minutes + self.check_out_after_minutes
        if now_minutes > latest_checkout:
            msg = _("Check-in is outside the allowed working window for today.")
            if strict:
                raise UserError(msg)
            return msg

        extra_late = LeaveRequest._approved_late_minutes(employee, check_date)
        late_limit = start_minutes + self.late_tolerance_minutes + extra_late
        if now_minutes > late_limit:
            if extra_late:
                return False
            return _(
                "Check-in is late (after %(time)s + %(min)s min tolerance).",
                time=start_t.strftime("%H:%M"),
                min=self.late_tolerance_minutes,
            )
        return False

    def validate_check_out(self, employee, check_dt=None):
        """Return warning message or raise UserError when checking out too early."""
        self.ensure_one()
        if self.schedule_enforcement == "none":
            return False

        check_dt = check_dt or fields.Datetime.now()
        tz = employee.tz or self.env.user.tz or "UTC"
        local_dt = self._local_dt(check_dt, tz)
        if not local_dt:
            return False

        check_date = local_dt.date()
        weekday = local_dt.weekday()
        work_line = self.get_work_day_line(weekday)
        holiday = self.is_public_holiday(check_date)
        strict = self.schedule_enforcement == "strict"
        LeaveRequest = self.env["smart.attendance.leave.request"]

        if LeaveRequest._has_approved_leave_day(employee, check_date):
            return False

        if holiday or not work_line or not work_line.is_work_day:
            return False

        end_t = self._float_to_time(work_line.hour_to)
        now_minutes = self._minutes_since_midnight(local_dt.time())
        end_minutes = self._minutes_since_midnight(end_t)

        extra_early = LeaveRequest._approved_early_leave_minutes(employee, check_date)
        early_limit = end_minutes - self.early_leave_tolerance_minutes - extra_early
        if now_minutes < early_limit:
            if extra_early:
                return False
            msg = _(
                "Check-out is early (before %(time)s − %(min)s min tolerance).",
                time=end_t.strftime("%H:%M"),
                min=self.early_leave_tolerance_minutes,
            )
            if strict:
                raise UserError(msg)
            return msg
        return False

    def expected_hours_on_date(self, check_date, weekday=None):
        self.ensure_one()
        weekday = weekday if weekday is not None else check_date.weekday()
        line = self.get_work_day_line(weekday)
        if not line or not line.is_work_day or self.is_public_holiday(check_date):
            return 0.0
        gross = line.hour_to - line.hour_from
        break_h = 0.0
        if line.break_minutes:
            break_h = max(0.0, line.break_hour_to - line.break_hour_from)
        return max(0.0, min(self.work_hours_per_day, gross - break_h))
