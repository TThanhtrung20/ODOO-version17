"""OCR utilities: parse OCR text to extract vendor, date, total and normalize values.

This module is intentionally dependency-light so it can be tested outside Odoo.
"""
from datetime import datetime
import re


def normalize_total(text):
    if not text:
        return None
    # Keep digits, dots and commas
    s = re.sub(r"[^0-9\.,]", "", text)
    if not s:
        return None

    # If both dot and comma present, determine which is the decimal separator
    if '.' in s and ',' in s:
        # the separator that appears last is likely the decimal separator
        if s.rfind('.') > s.rfind(','):
            # dot is decimal, remove commas
            s = s.replace(',', '')
        else:
            # comma is decimal, remove dots and convert comma to dot
            s = s.replace('.', '')
            s = s.replace(',', '.')
    else:
        # If only comma present and groups of 3 before comma -> treat comma as thousand sep
        m = re.match(r"^(\d{1,3}(?:[\.,]\d{3})+)([\.,]\d+)?$", s)
        if m and s.count(',') > 0:
            s = s.replace(',', '')
        else:
            # replace commas with dot for decimal if looks like decimal
            if s.count(',') == 1 and s.count('.') == 0:
                s = s.replace(',', '.')
            else:
                s = s.replace(',', '')

    try:
        if s == '':
            return None
        return float(s)
    except Exception:
        return None


def normalize_date(text):
    if not text:
        return None
    text = text.strip()
    # try common date formats
    formats = [
        '%d/%m/%Y', '%d/%m/%y', '%Y-%m-%d', '%d-%m-%Y', '%d.%m.%Y', '%Y.%m.%d',
        '%d %b %Y', '%d %B %Y'
    ]
    for fmt in formats:
        try:
            dt = datetime.strptime(text, fmt)
            return dt.date().isoformat()
        except Exception:
            continue

    # try to extract with regex groups
    m = re.search(r"(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})", text)
    if m:
        d, mth, y = m.groups()
        if len(y) == 2:
            y = '20' + y
        try:
            dt = datetime(int(y), int(mth), int(d))
            return dt.date().isoformat()
        except Exception:
            return None

    m = re.search(r"(\d{4})[/-](\d{1,2})[/-](\d{1,2})", text)
    if m:
        y, mth, d = m.groups()
        try:
            dt = datetime(int(y), int(mth), int(d))
            return dt.date().isoformat()
        except Exception:
            return None

    return None


def parse_ocr_text(text):
    """Return dict with vendor, date (ISO), total (float) and raw_text."""
    if not text:
        return {'vendor': None, 'date': None, 'total': None, 'text': ''}

    vendor = None
    total = None
    date = None

    # vendor heuristics
    for line in text.splitlines():
        if re.search(r"(supplier|vendor|nhà cung cấp|ncc|người bán|bên bán|nhacungcap)", line, re.IGNORECASE):
            parts = re.split(r"[:\-]\s*", line, maxsplit=1)
            vendor = parts[1].strip() if len(parts) > 1 else line.strip()
            break

    # date heuristics
    m = re.search(r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})", text)
    if m:
        date = normalize_date(m.group(1))
    else:
        m = re.search(r"(\d{4}[/-]\d{1,2}[/-]\d{1,2})", text)
        if m:
            date = normalize_date(m.group(1))

    # total heuristics
    # look for lines with total indicators
    for line in text.splitlines():
        if re.search(r"(total|tổng|amount|sum|than h|thanhtien|tien)", line, re.IGNORECASE):
            m = re.search(r"([\d.,]+)", line.replace(' ', ''))
            if m:
                total = normalize_total(m.group(1))
                break

    if total is None:
        nums = re.findall(r"[\d]{1,3}(?:[\.,][\d]{3})*(?:[\.,][\d]{1,2})?", text)
        if nums:
            total = normalize_total(nums[-1])

    return {'vendor': vendor, 'date': date, 'total': total, 'text': text}
