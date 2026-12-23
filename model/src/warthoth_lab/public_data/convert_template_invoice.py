"""Conversion of one full invoice of the invoices-and-receipts_ocr datasets."""

import re

from ..inference.build_contract_document import build_contract_document

# Names come joined to their address; the other fields are printed or absent without an annotation.
_NEVER_ANNOTATED = ["family", "header.due_date", "header.purchase_order_reference", "header.currency", "issuer.name",
                    "receiver.name", "lines.printed_line_number", "lines.product_code", "lines.unit",
                    "lines.discount", "lines.taxes.code", "lines.taxes.taxable_base", "lines.taxes.amount",
                    "lines.taxes.is_withholding", "header_taxes", "totals.discount_total", "totals.charge_total",
                    "totals.withholding_total"]
_ITEM_FIELDS = {"item_desc", "item_qty", "item_net_price", "item_net_worth", "item_vat", "item_gross_worth"}


def _read_amount(text: object) -> str | None:
    """Return an amount written as 2 550,00 in contract format, or None when it has another shape."""
    digits = re.sub(r"[\s$]", "", str(text))
    return digits.replace(",", ".") if re.fullmatch(r"\d+,\d{2}", digits) else None


def convert_template_invoice(label: dict) -> tuple[dict, list[str]] | None:
    """Return the contract reference and its unannotated fields, or None when any value is missing or odd."""
    header, items, summary = label["header"], label["items"], label["summary"]
    totals = {"subtotal": _read_amount(summary.get("total_net_worth")), "tax_total": _read_amount(summary.get("total_vat")),
              "grand_total": _read_amount(summary.get("total_gross_worth"))}
    date = re.fullmatch(r"(\d{2})/(\d{2})/(\d{4})", str(header.get("invoice_date")))
    identifiers = [header.get(name) for name in ("invoice_no", "seller_tax_id", "client_tax_id")]
    lines = []
    for item in items:
        rate = re.fullmatch(r"(\d+)\s*%", str(item.get("item_vat")))
        amounts = [_read_amount(item.get(name)) for name in ("item_net_price", "item_net_worth", "item_gross_worth")]
        quantity = _read_amount(item.get("item_qty"))
        if set(item) != _ITEM_FIELDS or not rate or not quantity or None in amounts:
            return None
        lines.append({"description": " ".join(item["item_desc"].split()), "quantity": quantity,
                      "unit_price": amounts[0], "taxable_base": amounts[1], "line_total": amounts[2],
                      "taxes": [{"code": "IVA", "rate": rate[1]}]})
    if not date or not lines or None in totals.values() or not all(identifiers):
        return None
    reference = build_contract_document({
        "header": {"number": identifiers[0], "issue_date": f"{date[3]}-{date[1]}-{date[2]}"},
        "issuer": {"tax_id": identifiers[1]}, "receiver": {"tax_id": identifiers[2]},
        "lines": lines, "totals": totals}, has_contract_format=True)
    return reference, list(_NEVER_ANNOTATED)
