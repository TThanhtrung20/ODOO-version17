# -*- coding: utf-8 -*-
import logging
import re
import unicodedata
from datetime import datetime

from odoo import _, api, fields, models

from odoo.addons.smart_inventory.models.product_compat import product_storable_vals

from .purchase_order import _supplier_code_from_partner

_logger = logging.getLogger(__name__)

RECEIVED_KEYWORDS = ("da nhan", "da giao", "đã nhận", "đã giao")
SKIP_NAME_KEYWORDS = ()  # import all rows including shipping fees as service


class SmartNvlsxImporter(models.AbstractModel):
    _name = "smart.nvlsx.importer"
    _description = "NVLSX Excel importer"

    @api.model
    def import_file(self, path="/tmp/nvlsx.xlsx", sheets=None, skip_existing=True):
        try:
            import openpyxl
        except ImportError as exc:
            raise RuntimeError("openpyxl is required on the Odoo server") from exc

        wb = openpyxl.load_workbook(path, data_only=True)
        sheet_names = sheets or wb.sheetnames
        stats = {"created": 0, "skipped": 0, "errors": 0, "sheets": {}}

        for sname in sheet_names:
            if sname not in wb.sheetnames:
                continue
            ws = wb[sname]
            if "THÁNG 04" in sname and "NVLSX" in sname:
                rows = self._parse_journal_sheet(ws)
            elif sname.startswith("NVLSX THÁNG"):
                rows = self._parse_monthly_sheet(ws, sname)
            else:
                continue
            sheet_stats = self._import_rows(rows, sname, skip_existing=skip_existing)
            stats["sheets"][sname] = sheet_stats
            stats["created"] += sheet_stats["created"]
            stats["skipped"] += sheet_stats["skipped"]
            stats["errors"] += sheet_stats["errors"]
        wb.close()
        _logger.info("NVLSX import finished: %s", stats)
        return stats

    def _parse_journal_sheet(self, ws):
        rows = []
        for idx, row in enumerate(ws.iter_rows(min_row=3, values_only=True), start=3):
            name = row[2] if len(row) > 2 else None
            if not name or not str(name).strip():
                continue
            rows.append(
                {
                    "row": idx,
                    "name": str(name).strip(),
                    "uom": str(row[3]).strip() if row[3] else "Cái",
                    "qty": self._float(row[4], 1.0),
                    "unit_price": self._float(row[5], 0.0),
                    "total": self._float(row[6], 0.0),
                    "purpose": str(row[7]).strip() if row[7] else "",
                    "vendor": str(row[8]).strip() if row[8] else "",
                    "requester": str(row[9]).strip() if row[9] else "",
                    "department": str(row[10]).strip() if row[10] else "",
                    "status": str(row[11]).strip() if row[11] else "",
                    "date": self._as_date(row[1]),
                }
            )
        return rows

    def _parse_monthly_sheet(self, ws, sheet_name):
        header = [str(c).strip().upper() if c else "" for c in next(ws.iter_rows(min_row=2, max_row=2, values_only=True))]
        layout = "qty_first" if len(header) > 1 and "SỐ LƯỢNG" in header[1] else "uom_first"
        rows = []
        for idx, row in enumerate(ws.iter_rows(min_row=3, values_only=True), start=3):
            name = row[0]
            if not name or not str(name).strip():
                continue
            name = str(name).strip()
            if layout == "qty_first":
                qty = self._float(row[1], 1.0)
                uom = str(row[2]).strip() if row[2] else "Cái"
                total = self._float(row[3], 0.0)
                unit_price = self._float(row[4], 0.0)
                vendor = str(row[5]).strip() if len(row) > 5 and row[5] else ""
                category = str(row[6]).strip() if len(row) > 6 and row[6] else ""
                date_val = self._as_date(row[7]) if len(row) > 7 else None
            else:
                uom = str(row[1]).strip() if row[1] else "Cái"
                qty = self._float(row[2], 1.0)
                unit_price = self._float(row[3], 0.0)
                total = self._float(row[4], 0.0)
                vendor = str(row[5]).strip() if len(row) > 5 and row[5] else ""
                category = str(row[6]).strip() if len(row) > 6 and row[6] else ""
                date_val = self._as_date(row[7]) if len(row) > 7 else None

            if not unit_price and qty and total:
                unit_price = total / qty

            rows.append(
                {
                    "row": idx,
                    "name": name,
                    "uom": uom,
                    "qty": qty,
                    "unit_price": unit_price,
                    "total": total,
                    "purpose": category or "",
                    "vendor": vendor,
                    "requester": "",
                    "department_id": self._resolve_department(category or ""),
                    "status": "Đã nhận hàng" if qty else "",
                    "date": date_val or self._date_from_sheet_name(sheet_name),
                    "category": category,
                }
            )
        return rows

    def _import_rows(self, rows, sheet_name, skip_existing=True):
        Request = self.env["smart.purchase.request"].sudo()
        stats = {"created": 0, "skipped": 0, "errors": 0}
        for data in rows:
            key = f"NVLSX|{sheet_name}|{data['row']}"
            try:
                with self.env.cr.savepoint():
                    if skip_existing and Request.search([("nvlsx_import_key", "=", key)], limit=1):
                        stats["skipped"] += 1
                        continue
                    self._create_from_row(data, sheet_name, key)
                    stats["created"] += 1
                if stats["created"] % 100 == 0:
                    self.env.cr.commit()
            except Exception as exc:
                stats["errors"] += 1
                _logger.warning("NVLSX import error %s row %s: %s", sheet_name, data["row"], exc)
        self.env.cr.commit()
        return stats

    def _create_from_row(self, data, sheet_name, key):
        vendor = self._get_vendor(data["vendor"])
        product = self._get_product(data)
        requester = self._get_requester(data.get("requester"))
        received = self._is_received(data.get("status", ""))
        request_type = self._guess_request_type(data["name"], data.get("category", ""))

        req = self.env["smart.purchase.request"].sudo().create(
            {
                "name": self.env["ir.sequence"].next_by_code("smart.purchase.request") or "PRQ/IMP",
                "request_type": request_type,
                "state": "approved",
                "requester_id": requester.id,
                "department_id": self._resolve_department(data.get("department")),
                "vendor_id": vendor.id if vendor else False,
                "date_request": data["date"] or fields.Date.context_today(self),
                "date_required": data["date"] or False,
                "reason": self._build_reason(data, sheet_name),
                "nvlsx_import_key": key,
                "nvlsx_sheet": sheet_name,
                "nvlsx_category": data.get("category") or data.get("purpose") or "",
                "line_ids": [
                    (
                        0,
                        0,
                        {
                            "product_id": product.id,
                            "name": data["name"],
                            "quantity": data["qty"],
                            "estimated_price": data["unit_price"] or product.standard_price,
                        },
                    )
                ],
            }
        )

        if received and vendor:
            self._create_po_and_receipt(req, product, data)
        elif received:
            req.state = "done"
        return req

    def _create_po_and_receipt(self, request, product, data):
        partner = request.vendor_id
        po = self.env["purchase.order"].sudo().create(
            {
                "partner_id": partner.id,
                "partner_ref": _supplier_code_from_partner(partner),
                "origin": f"{request.name} ({request.nvlsx_sheet})",
                "company_id": request.company_id.id,
                "smart_purchase_request_id": request.id,
                "date_order": fields.Datetime.to_datetime(data["date"]) if data.get("date") else fields.Datetime.now(),
            }
        )
        self.env["purchase.order.line"].sudo().create(
            {
                "order_id": po.id,
                "product_id": product.id,
                "name": data["name"],
                "product_qty": data["qty"],
                "product_uom": product.uom_id.id,
                "price_unit": data["unit_price"] or product.standard_price,
                "date_planned": fields.Datetime.now(),
            }
        )
        po.button_confirm()
        request.write({"state": "po_created", "purchase_order_id": po.id})

        pickings = po.picking_ids.filtered(lambda p: p.picking_type_code == "incoming")
        for picking in pickings:
            for move in picking.move_ids:
                move.quantity = move.product_uom_qty
            picking.button_validate()
        request.state = "done"

    def _build_reason(self, data, sheet_name):
        parts = [f"Import NVLSX — {sheet_name}"]
        if data.get("purpose"):
            parts.append(f"Mục đích/PL: {data['purpose']}")
        if data.get("status"):
            parts.append(f"TT Excel: {data['status']}")
        return "\n".join(parts)

    def _resolve_department(self, name):
        if not name or not str(name).strip():
            return False
        label = str(name).strip()
        Department = self.env["hr.department"].sudo()
        dept = Department.search(
            [
                "|",
                "|",
                ("name", "=ilike", label),
                ("complete_name", "ilike", label),
                ("id", "=", label if label.isdigit() else 0),
            ],
            limit=1,
        )
        return dept.id if dept else False

    def _get_vendor(self, name):
        if not name:
            return self.env["res.partner"]
        Partner = self.env["res.partner"].sudo()
        vendor = Partner.search([("name", "=ilike", name.strip())], limit=1)
        if not vendor:
            vendor = Partner.create({"name": name.strip(), "supplier_rank": 1, "company_type": "company"})
        elif not vendor.supplier_rank:
            vendor.supplier_rank = 1
        return vendor

    def _get_product(self, data):
        Product = self.env["product.product"].sudo()
        name = data["name"]
        code = self._product_code(name, data.get("row", 0))
        product = Product.search([("default_code", "=", code)], limit=1)
        if not product:
            product = Product.search([("name", "=ilike", name)], limit=1)
        if product:
            return product

        warehouse = self.env["stock.warehouse"].search(
            [("company_id", "=", self.env.company.id)], limit=1
        )
        uom = self.env.ref("uom.product_uom_unit")
        vals = {
            "name": name,
            "default_code": code,
            "purchase_ok": True,
            **product_storable_vals(self.env, storable=True),
            "uom_id": uom.id,
            "uom_po_id": uom.id,
            "standard_price": data["unit_price"] or 0.0,
        }
        vals["type"] = "consu" if "is_storable" in Product._fields else "product"
        if warehouse:
            vals["company_id"] = warehouse.company_id.id
            vals["smart_warehouse_id"] = warehouse.id
        return Product.create(vals)

    def _product_code(self, name, row):
        slug = re.sub(r"[^A-Z0-9]+", "-", self._normalize(name).upper())[:18].strip("-")
        return f"NVX-{row:04d}-{slug}"[:32]

    def _get_requester(self, name):
        Users = self.env["res.users"].sudo()
        if name:
            user = Users.search([("name", "ilike", name)], limit=1)
            if user:
                return user
        return self.env.ref("base.user_admin")

    def _guess_request_type(self, name, category):
        low = (name + " " + (category or "")).lower()
        if any(k in low for k in ("máy ", "may ", "cân điện", "thiết bị")):
            return "equipment"
        if any(k in low for k in ("vận chuyển", "van chuyen", "phí ", "phi ", "tiền vận")):
            return "service"
        return "material"

    def _is_received(self, status):
        if not status:
            return True  # monthly rows without status = purchased line
        s = self._normalize(status)
        keys = [self._normalize(k) for k in RECEIVED_KEYWORDS]
        return any(k in s for k in keys)

    @staticmethod
    def _float(val, default=0.0):
        try:
            if val is None or val == "":
                return default
            return float(val)
        except (TypeError, ValueError):
            return default

    @staticmethod
    def _as_date(val):
        if isinstance(val, datetime):
            return val.date()
        return False

    def _date_from_sheet_name(self, sheet_name):
        m = re.search(r"THÁNG\s+(\d{2})\.(\d{4})", sheet_name)
        if m:
            month, year = int(m.group(1)), int(m.group(2))
            return fields.Date.from_string(f"{year}-{month:02d}-01")
        m = re.search(r"THÁNG\s+(\d{2})(?!\.)", sheet_name)
        if m:
            month = int(m.group(1))
            year = 2025 if month >= 4 else 2026
            return fields.Date.from_string(f"{year}-{month:02d}-01")
        return False

    @staticmethod
    def _normalize(text):
        if not text:
            return ""
        text = unicodedata.normalize("NFD", str(text))
        return "".join(c for c in text if unicodedata.category(c) != "Mn").lower()
