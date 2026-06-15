from odoo import _, fields, models
from odoo.exceptions import AccessError, ValidationError


class SmartAttendanceEditTimesWizard(models.TransientModel):
    _name = "smart.attendance.edit.times.wizard"
    _description = "Edit attendance check-in/out times"

    attendance_id = fields.Many2one(
        "smart.hr.attendance",
        required=True,
        readonly=True,
        ondelete="cascade",
    )
    employee_id = fields.Many2one(
        related="attendance_id.employee_id",
        readonly=True,
    )
    check_in = fields.Datetime(required=True)
    check_out = fields.Datetime()

    def action_apply(self):
        self.ensure_one()
        if not self.attendance_id._can_user_edit_times():
            raise AccessError(_("You are not allowed to edit this attendance time."))
        if self.check_out and self.check_out < self.check_in:
            raise ValidationError(_("Check Out cannot be earlier than Check In."))
        self._check_no_overlap()
        vals = {
            "check_in": self.check_in,
            "check_out": self.check_out,
            "in_mode": "manual",
        }
        if self.check_out:
            vals["out_mode"] = "manual"
        self.attendance_id.write(vals)
        return {"type": "ir.actions.client", "tag": "reload"}

    def _check_no_overlap(self):
        self.ensure_one()
        Attendance = self.env["smart.hr.attendance"].sudo()
        new_out = self.check_out or fields.Datetime.now()
        overlap = Attendance.search([
            ("employee_id", "=", self.attendance_id.employee_id.id),
            ("id", "!=", self.attendance_id.id),
            ("check_in", "<", new_out),
            "|",
            ("check_out", "=", False),
            ("check_out", ">", self.check_in),
        ], order="check_in asc", limit=1)
        if overlap:
            raise ValidationError(
                _(
                    "The new time overlaps another attendance record (%(start)s - %(end)s). "
                    "Please choose a time outside that range, or edit that record first.",
                    start=overlap.check_in,
                    end=overlap.check_out or _("not checked out"),
                )
            )
