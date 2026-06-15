"""Quick test script for OCR parsing utilities.

Run with: python scripts/test_ocr_utils.py

"""
import sys
from pathlib import Path

# Add utils folder to path so we can import ocr_utils without importing Odoo addons package
ROOT = Path(__file__).resolve().parents[1]
UTILS_DIR = ROOT / 'addons' / 'smart_inventory' / 'utils'
sys.path.insert(0, str(UTILS_DIR))

import json

from ocr_utils import parse_ocr_text


SAMPLES = [
    (
        "Supplier: ACME Co\nDate: 12/05/2024\nTotal: 1.234.567,89 VND",
        {'vendor': 'ACME Co', 'date': '2024-05-12', 'total': 1234567.89},
    ),
    (
        "NHÀ CUNG CẤP: Công ty XYZ\nNgày: 01-06-2025\nTỔNG: 2,345.67",
        {'vendor': 'Công ty XYZ', 'date': '2025-06-01', 'total': 2345.67},
    ),
    (
        "Random invoice\nAmount due 1500.00\nThank you",
        {'vendor': None, 'date': None, 'total': 1500.0},
    ),
]


def almost_equal(a, b):
    if a is None and b is None:
        return True
    try:
        return abs(a - b) < 0.01
    except Exception:
        return a == b


def run():
    ok = True
    for text, expected in SAMPLES:
        parsed = parse_ocr_text(text)
        print('\n--- SAMPLE ---')
        print('PARSED:', json.dumps(parsed, ensure_ascii=True))
        if expected['vendor']:
            if not parsed['vendor'] or expected['vendor'] not in parsed['vendor']:
                print('Vendor mismatch: expected', expected['vendor'])
                ok = False
        if expected['date']:
            if parsed['date'] != expected['date']:
                print('Date mismatch: expected', expected['date'])
                ok = False
        if expected['total'] is not None:
            if not almost_equal(parsed['total'], expected['total']):
                print('Total mismatch: expected', expected['total'])
                ok = False

    if ok:
        print('\nAll samples OK')
    else:
        print('\nSome samples failed')


if __name__ == '__main__':
    run()
