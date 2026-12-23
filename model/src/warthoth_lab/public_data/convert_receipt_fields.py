"""Conversion of one label of the synthetic receipts of five countries."""

import datetime
from decimal import Decimal

from ..inference.build_contract_document import build_contract_document

_COUNTRIES = {"US": "US", "UK": "GB", "IT": "IT", "DE": "DE", "FR": "FR"}
_DATE_FORMATS = {"US": "%m/%d/%Y", "DE": "%d.%m.%Y"}
# The tax of a line and the taxed amount are known to the label but not printed on every receipt.
_NEVER_ANNOTATED = ["header.currency", "lines.taxes", "header_taxes.taxable_base", "totals.tax_total"]


def _write_amount(value: float | None) -> str | None:
    """Write an amount with two decimals."""
    return None if value is None else f"{Decimal(str(value)):.2f}"


def convert_receipt_fields(fields: dict) -> tuple[dict, list[str], str, str | None] | None:
    """Return the contract reference, its unannotated fields, the country and the printed tax name."""
    try:
        date = datetime.datetime.strptime(fields["date"], _DATE_FORMATS.get(fields["locale"], "%d/%m/%Y"))
    except (TypeError, ValueError):
        return None
    lines = [{"description": line["name"], "line_total": _write_amount(line["total"]),
              # A single unit is not printed; the price of several is printed below the product.
              "quantity": str(line["qty"]) if line["qty"] != 1 else None,
              "unit_price": _write_amount(line["unit_price"]) if line["qty"] != 1 else None}
             for line in fields["lines"]]
    taxes, names = [], set()
    for tax in fields["taxes"]:
        name, _, printed_rate = tax["label"].partition(" ")
        names.add(name)
        taxes.append({"code": "IVA", "rate": printed_rate.strip(" %") or None, "amount": _write_amount(tax["amount"])})
    reference = build_contract_document({
        "family": "invoice", "header": {"number": fields["receipt_no"], "issue_date": f"{date:%Y-%m-%d}"},
        "issuer": {"name": fields["merchant"], "tax_id": (fields["tax_id"] or "").split(" ")[-1]},
        "lines": lines, "header_taxes": taxes,
        "totals": {"subtotal": _write_amount(fields["subtotal"]), "grand_total": _write_amount(fields["total"])},
    }, has_contract_format=True)
    return reference, list(_NEVER_ANNOTATED), _COUNTRIES[fields["locale"]], names.pop() if len(names) == 1 else None
