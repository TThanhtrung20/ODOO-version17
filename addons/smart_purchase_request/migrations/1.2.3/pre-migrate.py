# Migrate legacy text department -> hr.department Many2one before ORM drops the column.


def migrate(cr, version):
    cr.execute(
        """
        SELECT column_name FROM information_schema.columns
        WHERE table_name = 'smart_purchase_request' AND column_name = 'department'
        """
    )
    if not cr.fetchone():
        return

    cr.execute(
        """
        ALTER TABLE smart_purchase_request
        ADD COLUMN IF NOT EXISTS department_id INTEGER
        """
    )
    cr.execute(
        """
        UPDATE smart_purchase_request spr
        SET department_id = hd.id
        FROM hr_department hd
        WHERE spr.department IS NOT NULL
          AND btrim(spr.department) <> ''
          AND spr.department_id IS NULL
          AND (
            hd.name->>'en_US' ILIKE btrim(spr.department)
            OR hd.name->>'vi_VN' ILIKE btrim(spr.department)
            OR hd.complete_name ILIKE '%' || btrim(spr.department) || '%'
          )
        """
    )
