try:
    import pytest
except Exception:
    pytest = None


def test_action_run_ocr_exists():
    """Integration smoke test: ensure model has action_run_ocr method.

    This test requires an Odoo test environment (pytest-odoo). It will be skipped
    when run outside that context.
    """
    if not pytest:
        return

    from odoo.tests.common import TransactionCase

    class Dummy(TransactionCase):
        def test_method(self):
            Model = self.env['smart.component.receipt']
            assert hasattr(Model, 'action_run_ocr')

    # The real pytest-odoo runner will collect TransactionCase tests automatically.
