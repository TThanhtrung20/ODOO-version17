import unittest
from addons.smart_inventory.utils.ocr_utils import parse_ocr_text


class TestOCRUtils(unittest.TestCase):
    def test_sample_acme(self):
        text = "Supplier: ACME Co\nDate: 12/05/2024\nTotal: 1.234.567,89 VND"
        parsed = parse_ocr_text(text)
        self.assertIn('ACME', parsed['vendor'])
        self.assertEqual(parsed['date'], '2024-05-12')
        self.assertAlmostEqual(parsed['total'], 1234567.89, places=2)

    def test_sample_vn(self):
        text = "NHÀ CUNG CẤP: Công ty XYZ\nNgày: 01-06-2025\nTỔNG: 2,345.67"
        parsed = parse_ocr_text(text)
        self.assertIn('Công ty XYZ', parsed['vendor'])
        self.assertEqual(parsed['date'], '2025-06-01')
        self.assertAlmostEqual(parsed['total'], 2345.67, places=2)

    def test_amount_fallback(self):
        text = "Random invoice\nAmount due 1500.00\nThank you"
        parsed = parse_ocr_text(text)
        self.assertAlmostEqual(parsed['total'], 1500.0, places=2)


if __name__ == '__main__':
    unittest.main()
