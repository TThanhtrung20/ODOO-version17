from datetime import datetime, timedelta

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tools import format_datetime


class SmartHrAttendance(models.Model):
    _name = "smart.hr.attendance"
    _description = "Attendance"
    _order = "check_in desc"
    _inherit = ["mail.thread"]

    _TIME_EDIT_FIELDS = frozenset({
        "employee_id",
        "check_in",
        "check_out",
        "in_mode",
        "out_mode",
    })

    def _default_employee(self):
        return self.env.user._get_smart_attendance_employee()

    employee_id = fields.Many2one(
        "hr.employee",
        string="Employee",
        default=_default_employee,
        required=True,
        ondelete="cascade",
        index=True,
        tracking=True,
    )
    department_id = fields.Many2one(
        "hr.department",
        related="employee_id.department_id",
        store=True,
        readonly=True,
    )
    check_in = fields.Datetime(
        string="Check In",
        default=fields.Datetime.now,
        required=True,
        tracking=True,
    )
    check_out = fields.Datetime(string="Check Out", tracking=True)
    worked_hours = fields.Float(
        string="Worked Hours",
        compute="_compute_worked_hours",
        store=True,
        readonly=True,
    )
    expected_hours = fields.Float(
        string="Expected hours",
        compute="_compute_schedule_info",
        store=True,
        readonly=True,
    )
    is_late = fields.Boolean(
        string="Late",
        compute="_compute_schedule_info",
        store=True,
        readonly=True,
    )
    is_early_leave = fields.Boolean(
        string="Early leave",
        compute="_compute_schedule_info",
        store=True,
        readonly=True,
    )
    is_rest_day = fields.Boolean(
        string="Rest day",
        compute="_compute_schedule_info",
        store=True,
        readonly=True,
    )
    is_public_holiday = fields.Boolean(
        string="Public holiday",
        compute="_compute_schedule_info",
        store=True,
        readonly=True,
    )
    color = fields.Integer(compute="_compute_color")
    in_mode = fields.Selection(
        selection=[
            ("kiosk", "Kiosk"),
            ("systray", "Systray"),
            ("manual", "Manual"),
        ],
        readonly=True,
        default="manual",
    )
    out_mode = fields.Selection(
        selection=[
            ("kiosk", "Kiosk"),
            ("systray", "Systray"),
            ("manual", "Manual"),
        ],
        readonly=True,
        default="manual",
    )
    in_latitude = fields.Float(digits=(10, 7), readonly=True)
    in_longitude = fields.Float(digits=(10, 7), readonly=True)
    in_ip_address = fields.Char(readonly=True)
    in_browser = fields.Char(readonly=True)
    out_latitude = fields.Float(digits=(10, 7), readonly=True)
    out_longitude = fields.Float(digits=(10, 7), readonly=True)
    out_ip_address = fields.Char(readonly=True)
    out_browser = fields.Char(readonly=True)
    in_location = fields.Char(
        string="Check-in location",
        compute="_compute_location_labels",
        store=True,
    )
    out_location = fields.Char(
        string="Check-out location",
        compute="_compute_location_labels",
        store=True,
    )
    in_map_url = fields.Char(string="Check-in map", compute="_compute_map_urls")
    out_map_url = fields.Char(string="Check-out map", compute="_compute_map_urls")
    can_edit_times = fields.Boolean(compute="_compute_can_edit_times")

    @api.depends("in_latitude", "in_longitude", "out_latitude", "out_longitude")
    def _compute_location_labels(self):
        for attendance in self:
            attendance.in_location = attendance._location_label(
                attendance.in_latitude, attendance.in_longitude
            )
            attendance.out_location = attendance._location_label(
                attendance.out_latitude, attendance.out_longitude
            )

    @api.depends("in_latitude", "in_longitude", "out_latitude", "out_longitude")
    def _compute_map_urls(self):
        for attendance in self:
            attendance.in_map_url = attendance._map_url(
                attendance.in_latitude, attendance.in_longitude
            )
            attendance.out_map_url = attendance._map_url(
                attendance.out_latitude, attendance.out_longitude
            )

    @api.model
    def _location_label(self, latitude, longitude):
        if latitude and longitude:
            return f"{latitude:.6f}, {longitude:.6f}"
        return _("No GPS location")

    @api.model
    def _map_url(self, latitude, longitude):
        if latitude and longitude:
            return f"https://www.google.com/maps?q={latitude},{longitude}"
        return False

    @api.depends("employee_id", "employee_id.user_id", "employee_id.attendance_manager_id")
    def _compute_can_edit_times(self):
        for attendance in self:
            attendance.can_edit_times = attendance._can_user_edit_times()

    def _can_user_edit_times(self):
        """Own shifts: systray only. HR may correct other employees' records."""
        self.ensure_one()
        user = self.env.user
        employee = self.employee_id
        if employee.user_id == user:
            return False
        if user.has_group("smart_attendance.group_smart_attendance_manager"):
            return True
        if user.has_group("smart_attendance.group_smart_attendance_officer"):
            return employee.attendance_manager_id == user
        return False

    @api.depends("check_in", "check_out", "employee_id", "employee_id.company_id")
    def _compute_schedule_info(self):
        for attendance in self:
            attendance.expected_hours = 0.0
            attendance.is_late = False
            attendance.is_early_leave = False
            attendance.is_rest_day = False
            attendance.is_public_holiday = False
            if not attendance.check_in or not attendance.employee_id:
                continue
            config = attendance.employee_id.company_id.smart_attendance_config()
            tz = attendance.employee_id.tz or "UTC"
            local_dt = config._local_dt(attendance.check_in, tz)
            if not local_dt:
                continue
            check_date = local_dt.date()
            weekday = local_dt.weekday()
            work_line = config.get_work_day_line(weekday)
            holiday = config.is_public_holiday(check_date)
            attendance.is_public_holiday = bool(holiday)
            attendance.expected_hours = config.expected_hours_on_date(check_date, weekday)
            if holiday or not work_line or not work_line.is_work_day:
                attendance.is_rest_day = not holiday
                continue
            start_t = config._float_to_time(work_line.hour_from)
            end_t = config._float_to_time(work_line.hour_to)
            start_minutes = config._minutes_since_midnight(start_t)
            end_minutes = config._minutes_since_midnight(end_t)
            LeaveRequest = self.env["smart.attendance.leave.request"]
            check_minutes = config._minutes_since_midnight(local_dt.time())
            extra_late = LeaveRequest._approved_late_minutes(
                attendance.employee_id, check_date
            )
            attendance.is_late = check_minutes > start_minutes + config.late_tolerance_minutes + extra_late
            if attendance.check_out:
                out_local = config._local_dt(attendance.check_out, tz)
                if out_local:
                    out_minutes = config._minutes_since_midnight(out_local.time())
                    extra_early = LeaveRequest._approved_early_leave_minutes(
                        attendance.employee_id, check_date
                    )
                    attendance.is_early_leave = out_minutes < end_minutes - config.early_leave_tolerance_minutes - extra_early

    @api.depends("check_in", "check_out")
    def _compute_worked_hours(self):
        for attendance in self:
            if attendance.check_out and attendance.check_in:
                delta = attendance.check_out - attendance.check_in
                attendance.worked_hours = delta.total_seconds() / 3600.0
            else:
                attendance.worked_hours = 0.0

    def _compute_color(self):
        for attendance in self:
            if attendance.check_out:
                attendance.color = 1 if attendance.worked_hours > 16 else 0
            else:
                attendance.color = (
                    1
                    if attendance.check_in < (datetime.today() - timedelta(days=1))
                    else 10
                )

    @api.constrains("check_in", "check_out")
    def _check_validity_check_in_check_out(self):
        for attendance in self:
            if attendance.check_in and attendance.check_out and attendance.check_out < attendance.check_in:
                raise ValidationError(_('"Check Out" time cannot be earlier than "Check In" time.'))

    @api.constrains("check_in", "check_out", "employee_id")
    def _check_validity(self):
        for attendance in self:
            last_before_check_in = self.search([
                ("employee_id", "=", attendance.employee_id.id),
                ("check_in", "<=", attendance.check_in),
                ("id", "!=", attendance.id),
            ], order="check_in desc", limit=1)
            if (
                last_before_check_in
                and last_before_check_in.check_out
                and last_before_check_in.check_in <= attendance.check_in
                and attendance.check_in < last_before_check_in.check_out
            ):
                raise ValidationError(
                    _(
                        "Cannot create new attendance record for %(empl_name)s: "
                        "check-in time falls inside an existing shift (%(start)s – %(end)s). "
                        "Check out first or ask HR to correct the attendance.",
                        empl_name=attendance.employee_id.name,
                        start=format_datetime(
                            self.env, last_before_check_in.check_in, dt_format=False
                        ),
                        end=format_datetime(
                            self.env, last_before_check_in.check_out, dt_format=False
                        ),
                    )
                )

            if not attendance.check_out:
                open_attendance = self.search([
                    ("employee_id", "=", attendance.employee_id.id),
                    ("check_out", "=", False),
                    ("id", "!=", attendance.id),
                ], limit=1)
                if open_attendance:
                    raise ValidationError(
                        _(
                            "Cannot create new attendance record for %(empl_name)s, "
                            "the employee has not checked out since %(datetime)s",
                            empl_name=attendance.employee_id.name,
                            datetime=format_datetime(self.env, open_attendance.check_in, dt_format=False),
                        )
                    )
            else:
                last_before_check_out = self.search([
                    ("employee_id", "=", attendance.employee_id.id),
                    ("check_in", "<", attendance.check_out),
                    ("id", "!=", attendance.id),
                ], order="check_in desc", limit=1)
                if last_before_check_out and last_before_check_in != last_before_check_out:
                    raise ValidationError(
                        _(
                            "Cannot create new attendance record for %(empl_name)s, "
                            "the employee was already checked in on %(datetime)s",
                            empl_name=attendance.employee_id.name,
                            datetime=format_datetime(
                                self.env, last_before_check_out.check_in, dt_format=False
                            ),
                        )
                    )

    def copy(self, default=None):
        raise UserError(_("You cannot duplicate an attendance record."))

    def _raise_cannot_edit_times(self):
        raise AccessError(
            _(
                "You cannot edit check-in/out times on this screen. "
                "Use the check-in button in the top bar for your own shifts, "
                "or ask HR to correct this record."
            )
        )

    @api.model_create_multi
    def create(self, vals_list):
        if self.env.su:
            return super().create(vals_list)
        for vals in vals_list:
            employee = self.env["hr.employee"].browse(
                vals.get("employee_id") or self.default_get(["employee_id"])["employee_id"]
            )
            attendance = self.new({"employee_id": employee.id})
            if not attendance._can_user_edit_times():
                raise AccessError(
                    _(
                        "You cannot create attendance records manually. "
                        "Use the check-in button in the top bar, or ask HR."
                    )
                )
        return super().create(vals_list)

    def write(self, vals):
        if not self.env.su and self._TIME_EDIT_FIELDS & set(vals):
            for attendance in self:
                if not attendance._can_user_edit_times():
                    attendance._raise_cannot_edit_times()
        return super().write(vals)
