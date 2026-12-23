"""Tests of the invoice filter, with invented pages."""

from warthoth_lab.public_data.is_invoice_text import is_invoice_text


def test_only_invoices_with_a_total_pass():
    """Internal forms and pages without a total stay out."""
    assert is_invoice_text("INVOICE\nBlue pens 10.00\nTotal 1,210.00")
    assert not is_invoice_text("CHECK REQUEST\nInvoice 7\n10.00\nTotal 10.00")
    assert not is_invoice_text("INVOICE\nBlue pens 10.00")
