{
    "name": "Smart Attendance",
    "version": "2.1.2",
    "author": "LongDevLor",
    "category": "Human Resources/Attendances",
    "summary": "Employee check-in/out on standard HR employees (hr.employee)",
    "license": "LGPL-3",
    "depends": ["hr", "mail"],
    "data": [
        "security/smart_attendance_security.xml",
        "security/ir.model.access.csv",
        "data/attendance_officer_actions.xml",
        "views/smart_attendance_config_views.xml",
        "views/hr_employee_views.xml",
        "views/smart_hr_attendance_views.xml",
        "views/res_users_views.xml",
        "views/res_config_settings_views.xml",
        "views/menu_views.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "smart_attendance/static/src/components/attendance_menu/attendance_menu.js",
            "smart_attendance/static/src/components/attendance_menu/attendance_menu.xml",
            "smart_attendance/static/src/components/attendance_menu/attendance_menu.scss",
        ],
    },
    "installable": True,
    "application": True,
}
