from odoo import _, http
from odoo.http import request
from odoo.tools import float_round


class SmartAttendanceController(http.Controller):

    @staticmethod
    def _get_user_attendance_data(employee, user=None):
        user = user or employee.env.user
        company = user.company_id
        if not company.smart_attendance_from_systray:
            return {}
        if not employee:
            Employee = user.env["hr.employee"]
            return {
                "id": False,
                "display_systray": True,
                "needs_employee_setup": True,
                "attendance_state": "checked_out",
                "login": user.login,
                "employee_count": Employee.search_count([]),
                "unlinked_employee_count": Employee.search_count([("user_id", "=", False)]),
            }
        return {
            "id": employee.id,
            "hours_today": float_round(employee.hours_today, precision_digits=2),
            "hours_previously_today": float_round(employee.hours_previously_today, precision_digits=2),
            "last_attendance_worked_hours": float_round(
                employee.last_attendance_worked_hours, precision_digits=2
            ),
            "last_check_in": employee.last_check_in,
            "attendance_state": employee.attendance_state,
            "display_systray": company.smart_attendance_from_systray,
            "needs_employee_setup": False,
        }

    @staticmethod
    def _get_geoip_response(mode, latitude=False, longitude=False):
        geoip = request.geoip
        return {
            "latitude": latitude or (geoip.location.latitude if geoip else False),
            "longitude": longitude or (geoip.location.longitude if geoip else False),
            "ip_address": geoip.ip if geoip else False,
            "browser": request.httprequest.user_agent.browser,
            "mode": mode,
        }

    @http.route("/smart_attendance/attendance_user_data", type="json", auth="user")
    def user_attendance_data(self):
        user = request.env.user
        employee = user._get_smart_attendance_employee()
        return self._get_user_attendance_data(employee, user=user)

    @http.route("/smart_attendance/systray_check_in_out", type="json", auth="user")
    def systray_attendance(self, latitude=False, longitude=False):
        user = request.env.user
        employee = user._get_smart_attendance_employee()
        if not employee:
            return {}
        geo = self._get_geoip_response("systray", latitude=latitude, longitude=longitude)
        employee._attendance_action_change(geo)
        return self._get_user_attendance_data(employee, user=request.env.user)
