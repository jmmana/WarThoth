"""Conversion of one label of the Portuguese invoices and receipts dataset."""

import re
from decimal import Decimal

from ..inference.build_contract_document import build_contract_document

_NEVER_ANNOTATED = ["family", "header.due_date", "header.currency", "header.purchase_order_reference", "issuer.name",
                    "receiver.name", "lines", "header_taxes", "totals.subtotal", "totals.discount_total",
                    "totals.charge_total", "totals.withholding_total"]


def _read_amount(text: str) -> str:
    """Return an amount written with a decimal comma in contract format, or nothing when it is not one."""
    text = text.strip()
    return text.replace(",", ".") if re.fullmatch(r"\d+([.,]\d{1,2})?", text) else ""


def _is_whole_tax(tax: str, total: str) -> bool:
    """Tell whether the tax fits one Portuguese rate; with two rates the dataset keeps only one of them."""
    base = Decimal(total) - Decimal(tax)
    return any(abs(base * rate / 100 - Decimal(tax)) <= Decimal("0.02") for rate in (6, 13, 23))


def convert_portuguese_label(label: dict) -> tuple[dict, list[str]] | None:
    """Return the contract reference and its unannotated fields, or None without a readable total."""
    total, tax = _read_amount(label["total"]), _read_amount(label["iva_amount"])
    if not total:
        return None
    if tax and not _is_whole_tax(tax, total):
        tax = ""
    date = label["date"].strip() if re.fullmatch(r"\d{4}-\d{2}-\d{2}", label["date"].strip()) else ""
    values = {"header.number": label["invoice_number"].strip(), "header.issue_date": date,
              "issuer.tax_id": label["nif_seller"].strip(), "receiver.tax_id": label["nif_buyer"].strip(),
              "totals.tax_total": tax}
    # The names were transcribed in lower case, so they are not asked for. An empty label may be a missing one.
    omitted = _NEVER_ANNOTATED + [name for name, value in values.items() if not value]
    reference = build_contract_document({
        "header": {"number": values["header.number"], "issue_date": date},
        "issuer": {"tax_id": values["issuer.tax_id"]}, "receiver": {"tax_id": values["receiver.tax_id"]},
        "totals": {"tax_total": tax, "grand_total": total}}, has_contract_format=True)
    return reference, omitted
