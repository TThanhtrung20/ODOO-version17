def migrate(cr, version):
    """Link admin user to default employee if no employee exists yet."""
    cr.execute("""
        SELECT 1 FROM smart_hr_employee WHERE user_id IS NOT NULL LIMIT 1
    """)
    if cr.fetchone():
        return
    for login, name in (("admin", "Administrator"), ("demo", "Marc Demo")):
        cr.execute("""
            INSERT INTO smart_hr_employee (name, active, user_id, company_id, create_uid, write_uid, create_date, write_date)
            SELECT %s, true, u.id, u.company_id, 1, 1, NOW() AT TIME ZONE 'UTC', NOW() AT TIME ZONE 'UTC'
            FROM res_users u
            WHERE u.login = %s AND NOT EXISTS (
                SELECT 1 FROM smart_hr_employee e WHERE e.user_id = u.id
            )
            LIMIT 1
        """, (name, login))
