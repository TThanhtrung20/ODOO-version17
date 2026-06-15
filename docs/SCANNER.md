# Scanner Features (Smart Inventory)

This document explains how to use barcode scanning and document camera capture in Smart Inventory.

## What it does
- Scan product barcodes on stock receipts/transfers using a USB scanner or typed code.
- Capture or upload supplier documents, such as delivery notes or invoices, on receipts.
- Run OCR on component receipt documents to extract vendor, date and total amount heuristically.

## Barcode scan on stock receipts
1. In Odoo, go to `Smart Inventory > Operations > Barcode Scan`.
2. Create or open a receipt such as `WH/IN/00003`.
3. Save the receipt first.
4. Click `Scan Barcode`.
5. Select an existing `Product`, or scan/type a product barcode, internal reference, or serial code.
6. Click `Close` when finished. The scanned product is added to the receipt operations.

The `Product` field is useful when users do not know the barcode. Type part of the product name,
for example `Banh xe`, select the product from the dropdown, then click `Add`.

## Document capture on stock receipts
1. Open a saved stock receipt/transfer, for example `WH/IN/00003`.
2. Open the `Documents` tab.
3. Use `Scanned Document` to upload a file, or click `Capture` to use the browser camera.
4. Allow camera access in the browser.
5. Click `Take photo`; the image is saved to the receipt as `scan.jpg`.

## Document capture and OCR on component receipts
1. In Odoo, go to `Component Receipts` and open or create a receipt record.
2. Save the record first; the capture button requires a saved record.
3. Click `Capture` to open your browser camera and take a photo.
4. The photo is uploaded to `Scanned Document` and filename set to `scan.jpg`.
5. Click `Run OCR` to parse the image on the server and fill `OCR Text`, `OCR Vendor`, `OCR Date`, and `OCR Total`.

## Requirements for OCR
- Tesseract OCR engine installed on the host.
  - Windows: download from `https://github.com/tesseract-ocr/tesseract`.
  - Linux (Debian/Ubuntu): `sudo apt install tesseract-ocr`.
- Python packages in your test/dev environment:

```bash
pip install -r requirements_test.txt
```

This installs `pytesseract` and `Pillow` used by the server-side OCR helper.

For PDF to image conversion you also need Poppler:

```bash
sudo apt install poppler-utils
```

On Windows, download Poppler binaries and add them to `PATH`:
`https://github.com/oschwartz10612/poppler-windows/releases`

The `requirements_test.txt` file includes `pdf2image`, which uses Poppler to convert PDFs to images.

## Notes
- Barcode scan currently uses a USB scanner or manual text input, not live camera barcode decoding.
- Camera capture requires HTTPS in most browsers or `localhost`.
- OCR parsing uses simple heuristics and may not extract data reliably for every document layout.

## Troubleshooting
- If `Capture` is not visible, upgrade the relevant module and refresh Odoo with `Ctrl + F5`.
- If the browser blocks camera access, make sure you are using `http://localhost:8069` or HTTPS.
- If `Run OCR` raises an error, ensure Tesseract is installed and accessible in the server `PATH`.
- For PDF support, ensure Poppler `pdftoppm` is on `PATH`.

## Additional tools
- `scripts/migrate_ocr_partners.py` writes a template CSV at `exports/ocr_vendors.csv`; populate or extend it to batch-create partners from OCR results.

## Next steps
- Add live camera barcode/QR decoding.
- Improve parsing rules for Vietnamese and English invoice templates.
- Add cloud OCR integration for improved accuracy.
- Add broader integration tests for receipt document capture.
