import base64
import calendar
import io
from datetime import datetime, time, timedelta

import pytz
import xlsxwriter

from odoo import _, fields, models
from odoo.exceptions import UserError


class SmartAttendanceExportWizard(models.TransientModel):
    _name = "smart.attendance.export.wizard"
    _description = "Export monthly attendance report"

    company_id = fields.Many2one(
        "res.company",
        default=lambda self: self.env.company,
        required=True,
    )
    date_from = fields.Date(
        string="From",
        default=lambda self: self._default_date_from(),
        required=True,
    )
    date_to = fields.Date(
        string="To",
        default=lambda self: self._default_date_to(),
        required=True,
    )
    include_archived = fields.Boolean(string="Include archived employees")
    report_file = fields.Binary(readonly=True)
    report_filename = fields.Char(readonly=True)

    def _default_date_from(self):
        today = fields.Date.context_today(self)
        return today.replace(day=1)

    def _default_date_to(self):
        today = fields.Date.context_today(self)
        last_day = calendar.monthrange(today.year, today.month)[1]
        return today.replace(day=last_day)

    def action_export_xlsx(self):
        self.ensure_one()
        if self.date_to < self.date_from:
            raise UserError(_("The end date must be on or after the start date."))
        if (self.date_to - self.date_from).days > 62:
            raise UserError(_("Export one or two months at a time to keep the report readable."))

        content = self._build_xlsx()
        filename = "bang_cham_cong_%s_%s.xlsx" % (
            self.date_from.strftime("%Y%m%d"),
            self.date_to.strftime("%Y%m%d"),
        )
        self.write({
            "report_file": base64.b64encode(content),
            "report_filename": filename,
        })
        return {
            "type": "ir.actions.act_url",
            "url": (
                "/web/content?model=%s&id=%s&field=report_file"
                "&filename_field=report_filename&download=true"
            ) % (self._name, self.id),
            "target": "self",
        }

    def _build_xlsx(self):
        dates = self._date_range()
        employees = self._get_employees()
        attendance_map = self._attendance_by_employee_day(employees, dates)
        config = self.company_id.smart_attendance_config()

        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {"in_memory": True})
        worksheet = workbook.add_worksheet(self._sheet_name())
        worksheet.freeze_panes(4, 4)
        worksheet.hide_gridlines(2)

        formats = self._xlsx_formats(workbook)
        day_count = len(dates)
        first_day_col = 4
        total_col = first_day_col + day_count
        last_col = total_col + 5

        worksheet.merge_range(0, 0, 0, last_col, _("BẢNG CHẤM CÔNG"), formats["title"])
        worksheet.merge_range(
            1,
            0,
            1,
            last_col,
            self._period_label(),
            formats["period"],
        )

        headers = [
            _("STT"),
            _("Họ và tên"),
            _("MSNV"),
            _("Ngày vào làm"),
        ]
        for index, header in enumerate(headers):
            worksheet.merge_range(2, index, 3, index, header, formats["header"])

        worksheet.merge_range(2, first_day_col, 2, total_col - 1, _("Ngày công"), formats["header"])
        for offset, report_date in enumerate(dates):
            worksheet.write(3, first_day_col + offset, report_date.day, formats["day_header"])

        summary_headers = [
            _("Tổng giờ"),
            _("Công quy đổi"),
            _("Đi muộn"),
            _("Về sớm"),
            _("Nghỉ lễ"),
            _("Ngày nghỉ"),
        ]
        for offset, header in enumerate(summary_headers):
            worksheet.merge_range(2, total_col + offset, 3, total_col + offset, header, formats["header"])

        for row_index, employee in enumerate(employees, start=4):
            employee_days = attendance_map.get(employee.id, {})
            worksheet.write_number(row_index, 0, row_index - 3, formats["cell_center"])
            worksheet.write(row_index, 1, employee.name or "", formats["cell_text"])
            worksheet.write(row_index, 2, self._employee_code(employee), formats["cell_center"])
            self._write_employee_start_date(worksheet, row_index, employee, formats)

            total_hours = 0.0
            late_days = set()
            early_days = set()
            holiday_days = set()
            rest_days = set()
            for offset, report_date in enumerate(dates):
                data = employee_days.get(report_date, {})
                hours = round(data.get("hours", 0.0), 2)
                if hours:
                    worksheet.write_number(row_index, first_day_col + offset, hours, formats["hour"])
                    total_hours += hours
                else:
                    worksheet.write_blank(row_index, first_day_col + offset, None, formats["hour"])
                if data.get("late"):
                    late_days.add(report_date)
                if data.get("early"):
                    early_days.add(report_date)
                if data.get("holiday"):
                    holiday_days.add(report_date)
                if data.get("rest"):
                    rest_days.add(report_date)

            work_days = total_hours / (config.work_hours_per_day or 8.0)
            worksheet.write_number(row_index, total_col, total_hours, formats["total"])
            worksheet.write_number(row_index, total_col + 1, round(work_days, 2), formats["total"])
            worksheet.write_number(row_index, total_col + 2, len(late_days), formats["total"])
            worksheet.write_number(row_index, total_col + 3, len(early_days), formats["total"])
            worksheet.write_number(row_index, total_col + 4, len(holiday_days), formats["total"])
            worksheet.write_number(row_index, total_col + 5, len(rest_days), formats["total"])

        total_row = 4 + len(employees)
        worksheet.merge_range(total_row, 0, total_row, 3, _("Tổng cộng"), formats["total_label"])
        for col in range(first_day_col, last_col + 1):
            col_letter = xlsxwriter.utility.xl_col_to_name(col)
            worksheet.write_formula(
                total_row,
                col,
                "=SUM(%s5:%s%s)" % (col_letter, col_letter, total_row),
                formats["grand_total"],
            )

        worksheet.set_column(0, 0, 6)
        worksheet.set_column(1, 1, 28)
        worksheet.set_column(2, 2, 10)
        worksheet.set_column(3, 3, 14)
        worksheet.set_column(first_day_col, total_col - 1, 5)
        worksheet.set_column(total_col, last_col, 11)
        worksheet.set_row(0, 28)
        worksheet.set_row(1, 24)
        worksheet.set_row(2, 24)
        worksheet.set_row(3, 24)
        worksheet.autofilter(3, 0, max(total_row, 4), last_col)
        worksheet.set_landscape()
        worksheet.fit_to_pages(1, 0)
        worksheet.set_margins(left=0.25, right=0.25, top=0.5, bottom=0.5)

        workbook.close()
        output.seek(0)
        return output.read()

    def _xlsx_formats(self, workbook):
        border = {"border": 1, "border_color": "#595959"}
        return {
            "title": workbook.add_format({
                "bold": True,
                "font_size": 16,
                "align": "center",
                "valign": "vcenter",
            }),
            "period": workbook.add_format({
                "bold": True,
                "font_size": 12,
                "align": "center",
                "valign": "vcenter",
            }),
            "header": workbook.add_format({
                **border,
                "bold": True,
                "align": "center",
                "valign": "vcenter",
                "text_wrap": True,
                "bg_color": "#D9EAD3",
            }),
            "day_header": workbook.add_format({
                **border,
                "bold": True,
                "align": "center",
                "valign": "vcenter",
                "bg_color": "#EAF4E2",
            }),
            "cell_text": workbook.add_format({**border, "valign": "vcenter"}),
            "cell_center": workbook.add_format({**border, "align": "center", "valign": "vcenter"}),
            "date": workbook.add_format({
                **border,
                "align": "center",
                "valign": "vcenter",
                "num_format": "dd/mm/yyyy",
            }),
            "hour": workbook.add_format({
                **border,
                "align": "center",
                "valign": "vcenter",
                "num_format": "0.##",
            }),
            "total": workbook.add_format({
                **border,
                "bold": True,
                "align": "center",
                "valign": "vcenter",
                "num_format": "0.##",
                "bg_color": "#FFF2CC",
            }),
            "total_label": workbook.add_format({
                **border,
                "bold": True,
                "align": "right",
                "valign": "vcenter",
                "bg_color": "#FCE5CD",
            }),
            "grand_total": workbook.add_format({
                **border,
                "bold": True,
                "align": "center",
                "valign": "vcenter",
                "num_format": "0.##",
                "bg_color": "#FCE5CD",
            }),
        }

    def _date_range(self):
        days = []
        current = self.date_from
        while current <= self.date_to:
            days.append(current)
            current += timedelta(days=1)
        return days

    def _sheet_name(self):
        if self.date_from.month == self.date_to.month and self.date_from.year == self.date_to.year:
            return "Thang %s_%s" % (self.date_from.month, self.date_from.year)
        return "Cham cong"

    def _period_label(self):
        if self.date_from.month == self.date_to.month and self.date_from.year == self.date_to.year:
            return _("Tháng %(month)s/%(year)s", month=self.date_from.month, year=self.date_from.year)
        return _(
            "Từ %(date_from)s đến %(date_to)s",
            date_from=fields.Date.to_string(self.date_from),
            date_to=fields.Date.to_string(self.date_to),
        )

    def _get_employees(self):
        domain = [
            "|",
            ("company_id", "=", False),
            ("company_id", "=", self.company_id.id),
        ]
        Employee = self.env["hr.employee"].with_context(active_test=not self.include_archived)
        return Employee.search(domain, order="name")

    def _attendance_by_employee_day(self, employees, dates):
        if not employees or not dates:
            return {}
        date_from = min(dates)
        date_to = max(dates)
        search_from = datetime.combine(date_from - timedelta(days=1), time.min)
        search_to = datetime.combine(date_to + timedelta(days=1), time.max)
        attendances = self.env["smart.hr.attendance"].sudo().search([
            ("employee_id", "in", employees.ids),
            ("check_in", "<=", search_to),
            "|",
            ("check_out", ">=", search_from),
            ("check_out", "=", False),
        ])
        result = {employee.id: {} for employee in employees}
        now = fields.Datetime.now()
        for attendance in attendances:
            employee = attendance.employee_id
            tz = pytz.timezone(employee.tz or self.env.user.tz or "UTC")
            check_in = self._to_local(attendance.check_in, tz)
            check_out = self._to_local(attendance.check_out or now, tz)
            if not check_in or not check_out:
                continue
            current_date = max(check_in.date(), date_from)
            last_date = min(check_out.date(), date_to)
            while current_date <= last_date:
                day_start = tz.localize(datetime.combine(current_date, time.min))
                day_end = tz.localize(datetime.combine(current_date + timedelta(days=1), time.min))
                overlap_start = max(check_in, day_start)
                overlap_end = min(check_out, day_end)
                if overlap_end > overlap_start:
                    config = employee.company_id.smart_attendance_config()
                    worked_seconds = (overlap_end - overlap_start).total_seconds()
                    worked_seconds -= attendance._break_overlap_seconds(
                        config, current_date, overlap_start, overlap_end, tz
                    )
                    data = result.setdefault(employee.id, {}).setdefault(
                        current_date,
                        {
                            "hours": 0.0,
                            "late": False,
                            "early": False,
                            "holiday": False,
                            "rest": False,
                        },
                    )
                    data["hours"] += max(0.0, worked_seconds) / 3600.0
                    data["late"] = data["late"] or attendance.is_late
                    data["early"] = data["early"] or attendance.is_early_leave
                    data["holiday"] = data["holiday"] or attendance.is_public_holiday
                    data["rest"] = data["rest"] or attendance.is_rest_day
                current_date += timedelta(days=1)
        return result

    def _to_local(self, value, timezone):
        if not value:
            return False
        if value.tzinfo is None:
            value = pytz.utc.localize(value)
        return value.astimezone(timezone)

    def _employee_code(self, employee):
        for field_name in ("barcode", "identification_id", "registration_number"):
            if field_name in employee._fields and employee[field_name]:
                return employee[field_name]
        return ""

    def _write_employee_start_date(self, worksheet, row_index, employee, formats):
        for field_name in ("first_contract_date", "joining_date"):
            if field_name in employee._fields and employee[field_name]:
                worksheet.write_datetime(
                    row_index,
                    3,
                    datetime.combine(employee[field_name], time.min),
                    formats["date"],
                )
                return
        worksheet.write_blank(row_index, 3, None, formats["date"])
