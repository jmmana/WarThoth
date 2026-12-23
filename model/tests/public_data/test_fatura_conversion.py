"""Tests of the FATURA conversion, with invented labels."""

from warthoth_lab.public_data.convert_fatura_label import convert_fatura_label


def _build_label(page: str) -> dict:
    """Build an invented label with the given page text."""
    texts = {"NUMBER": "INVOICE # INV/1-2/3", "DATE": "Date: 14-Apr-2022", "BUYER": "Bill to:Ana Luna\nCalle 1",
             "SUB_TOTAL": "SUB_TOTAL : 25.00  USD", "TAX": "TAX:VAT (4.00%):  1.00 USD", "TOTAL": "TOTAL : 26.00 USD",
             "SELLER_NAME": "Luna and Sons", "OTHER": page}
    return {name: {"text": text} for name, text in texts.items()} | {"LOGO": None, "TABLE": [[]]}


def test_lines_are_kept_only_when_they_add_up():
    """Lines come from the page text and the annotated subtotal confirms them."""
    reference, omitted = convert_fatura_label(_build_label("Item QUANTITY PRICE\nBlue pen. 2.00 $10.00\nCup. 1.00 $5.00"))
    assert [(line["description"], line["quantity"]) for line in reference["lines"]] == [("Blue pen.", "2.00"),
                                                                                     ("Cup.", "1.00")]
    assert "lines" not in omitted and "lines.line_total" in omitted
    reference, omitted = convert_fatura_label(_build_label("Blue pen. 2.00 $10.00"))
    assert reference["lines"] == [] and "lines" in omitted


def test_header_is_read_without_its_printed_labels():
    """Printed labels are removed and a field without annotation is left out."""
    reference, omitted = convert_fatura_label(_build_label(""))
    assert reference["header"]["number"] == "INV/1-2/3" and reference["header"]["issue_date"] == "2022-04-14"
    assert reference["receiver"]["name"] == "Ana Luna" and reference["header_taxes"][0]["rate"] == "4.00"
    assert reference["issuer"]["name"] == "Luna and Sons" and {"issuer.tax_id", "header.due_date"} <= set(omitted)
