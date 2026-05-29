from odoo import _, fields, models
from odoo.exceptions import UserError


class SmartNvlsxImportWizard(models.TransientModel):
    _name = "smart.nvlsx.import.wizard"
    _description = "Import NVLSX Excel"

    file_path = fields.Char(
        string="File path on server",
        default="/tmp/nvlsx.xlsx",
        required=True,
        help="Copy the Excel file into the Odoo container, e.g. docker cp file.xlsx odoo:/tmp/nvlsx.xlsx",
    )
    skip_existing = fields.Boolean(string="Skip already imported rows", default=True)

    def action_import(self):
        self.ensure_one()
        stats = self.env["smart.nvlsx.importer"].import_file(
            path=self.file_path,
            skip_existing=self.skip_existing,
        )
        message = _(
            "NVLSX import done: %(created)s created, %(skipped)s skipped, %(errors)s errors.",
            created=stats["created"],
            skipped=stats["skipped"],
            errors=stats["errors"],
        )
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("NVLSX Import"),
                "message": message,
                "type": "success" if not stats["errors"] else "warning",
                "sticky": True,
                "next": {"type": "ir.actions.act_window_close"},
            },
        }
