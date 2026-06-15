"""Export OCR vendors for batch partner creation or automatically create partners via Odoo RPC.

This script is a helper to run from a machine that has access to the Odoo Python environment
or via XML-RPC/JSON-RPC to the running Odoo server. Two modes:
- offline: export CSV with records needing partners
- rpc: connect to Odoo and create partners remotely (requires credentials)

Usage examples are in the file.
"""
from pathlib import Path
import csv

OUT = Path(__file__).resolve().parents[1] / 'exports'
OUT.mkdir(parents=True, exist_ok=True)

CSV_PATH = OUT / 'ocr_vendors.csv'

# Offline export: we expect user to run an SQL/select or use Odoo shell to generate CSV.
# This file writes a sample header and instructions.

with CSV_PATH.open('w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['receipt_id', 'ocr_vendor', 'ocr_date', 'ocr_total'])
    # This file is a template: real values should be exported from Odoo (via query or server script)
    w.writerow(['<id>', '<vendor name>', '<YYYY-MM-DD>', '<total>'])

print('Wrote template:', CSV_PATH)

# RPC mode placeholder (requires further implementation):
# - use xmlrpc.client to connect, search receipts with ocr_vendor and no ocr_partner_id
# - create res.partner where needed and write back ocr_partner_id

print('\nTo run RPC migration, use an Odoo shell or extend this script with your server credentials.')
