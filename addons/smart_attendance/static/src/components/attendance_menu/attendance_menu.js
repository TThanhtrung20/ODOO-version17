/** @odoo-module */

import { Component, useState } from "@odoo/owl";
import { deserializeDateTime } from "@web/core/l10n/dates";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { isIosApp } from "@web/core/browser/feature_detection";
import { ConnectionLostError } from "@web/core/network/rpc_service";
import { _t } from "@web/core/l10n/translation";

const { DateTime } = luxon;

export class SmartAttendanceMenu extends Component {
    static props = [];
    static template = "smart_attendance.AttendanceMenu";

    setup() {
        this.rpc = useService("rpc");
        this.action = useService("action");
        this.notification = useService("notification");
        this.employee = false;
        this.state = useState({
            checkedIn: false,
            isDisplayed: false,
        });
        this.date_formatter = registry.category("formatters").get("float_time");
        this.labels = {
            attendance: _t("Attendance"),
            before: _t("Before"),
            since: _t("Since"),
            totalToday: _t("Total today"),
            checkIn: _t("Check in"),
            checkOut: _t("Check out"),
            checkInSuccess: _t("Check in thành công"),
            checkOutSuccess: _t("Check out thành công"),
            setupHint: _t(
                "Your login is not linked to any employee. Open an employee form and set the User field, or use Link my login."
            ),
            setupHintLogin: _t("Current login: %s"),
            setupHintDetail: _t(
                "Having employees in the list is not enough — set the User field on your employee record to this login."
            ),
            openEmployees: _t("Open Employees"),
        };
        this.searchReadEmployee();
    }

    async searchReadEmployee() {
        const result = await this.rpc("/smart_attendance/attendance_user_data");
        this.employee = result || {};
        if (!this.employee.display_systray) {
            this.state.isDisplayed = false;
            return;
        }
        this.state.isDisplayed = true;
        this.needsEmployeeSetup = !!this.employee.needs_employee_setup;
        if (this.needsEmployeeSetup) {
            this.state.checkedIn = false;
            this.setupLogin = this.employee.login
                ? _t("Current login: %s", this.employee.login)
                : "";
            return;
        }
        this.hoursToday = this.date_formatter(this.employee.hours_today);
        this.hoursPreviouslyToday = this.date_formatter(this.employee.hours_previously_today);
        this.lastAttendanceWorkedHours = this.date_formatter(
            this.employee.last_attendance_worked_hours
        );
        this.lastCheckIn = this.employee.last_check_in
            ? deserializeDateTime(this.employee.last_check_in).toLocaleString(DateTime.TIME_SIMPLE)
            : "";
        this.state.checkedIn = this.employee.attendance_state === "checked_in";
        this.isFirstAttendance = this.employee.hours_previously_today === 0;
    }

    openEmployeesApp() {
        this.action.doAction("hr.open_view_employee_list_my");
    }

    async checking(latitude = false, longitude = false, wasCheckedIn = this.state.checkedIn) {
        try {
            await this.rpc("/smart_attendance/systray_check_in_out", {
                latitude,
                longitude,
            });
            await this.searchReadEmployee();
            this.notification.add(
                wasCheckedIn ? this.labels.checkOutSuccess : this.labels.checkInSuccess,
                {
                    title: this.labels.attendance,
                    type: "success",
                }
            );
        } catch (error) {
            if (error instanceof ConnectionLostError) {
                this.notification.add(
                    _t("Connection lost. Check in/out could not be recorded."),
                    {
                        title: _t("Attendance Error"),
                        type: "danger",
                    }
                );
            } else {
                throw error;
            }
        } finally {
            this._attendanceInProgress = false;
        }
    }

    async signInOut() {
        if (this._attendanceInProgress) {
            return;
        }
        this._attendanceInProgress = true;
        const wasCheckedIn = this.state.checkedIn;
        if (!isIosApp() && navigator.onLine && navigator.geolocation) {
            navigator.geolocation.getCurrentPosition(
                async ({ coords: { latitude, longitude } }) => {
                    await this.checking(latitude, longitude, wasCheckedIn);
                },
                async () => {
                    await this.checking(false, false, wasCheckedIn);
                },
                { enableHighAccuracy: true, timeout: 10000 }
            );
        } else {
            await this.checking(false, false, wasCheckedIn);
        }
    }
}

export const systraySmartAttendance = {
    Component: SmartAttendanceMenu,
};

registry.category("systray").add("smart_attendance.attendance_menu", systraySmartAttendance, {
    sequence: 101,
});
