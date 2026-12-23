"""Conversion of one label of the ReceiptBench dataset."""

import re
from decimal import Decimal, InvalidOperation

from ..inference.build_contract_document import build_contract_document
from .find_country_code import find_country_code

# Never annotated, or written in the item text instead of a column.
_NEVER_ANNOTATED = [
    "family", "header.due_date", "header.purchase_order_reference", "receiver", "header_taxes",
    "lines.printed_line_number", "lines.product_code", "lines.quantity", "lines.unit", "lines.unit_price",
    "lines.discount", "lines.taxes", "totals.subtotal", "totals.discount_total", "totals.charge_total",
    "totals.withholding_total",
]
# Charges and discounts belong to the totals of the contract, but this dataset lists them as items.
_NOT_A_PRODUCT = re.compile(r"service|charge|\bsc\b|svc|deliver|shipping|freight|discount|coupon|promo|saving|gratuity"
                            r"|\btips?\b|\bfees?\b|\bround|\btax|\bvat\b|\bgst\b|levy|deposit|balance|subtotal|total"
                            r"|voucher|refund|points|cash|change|packag|donation", re.IGNORECASE)


def _parse_amount(text: object) -> Decimal | None:
    """Parse an amount with a point for decimals and optional thousands commas."""
    try:
        amount = Decimal(str(text).strip().replace(",", ""))
    except InvalidOperation:
        return None
    return amount if amount.is_finite() else None


def _are_lines_usable(items: list[dict], total: Decimal) -> bool:
    """Tell whether every item is one whole product and the items explain the total."""
    products = [item for item in items if not item["ifTax"]]
    amounts = [_parse_amount(item["amount"]) for item in items]
    if not products or None in amounts or min(amounts) < 0 or abs(sum(amounts) - total) > Decimal("0.02"):
        return False
    # A leading quantity would teach the model to leave it inside the description.
    return not any(not item["content"].strip() or _NOT_A_PRODUCT.search(item["content"])
                   or re.match(r"\s*\d+\s*[xX*]?\s", item["content"]) for item in products)


def convert_receiptbench_label(label: dict) -> tuple[dict, list[str], str | None] | None:
    """Return the contract reference, its unannotated fields and the country, or None when it is not a purchase."""
    total, sellers = _parse_amount(label["std_total"]), [name.strip() for name in label["seller_name"] if name.strip()]
    if label["type"] != "other" or total is None or total <= 0 or len(sellers) != 1:
        return None
    omitted = list(_NEVER_ANNOTATED)
    # An empty label may be a value the annotators left out, so it is not asked for.
    header = {"number": label["invoice_number"], "issue_date": label["std_invoice_time"],
              "currency": label["std_curr"] if re.fullmatch("[A-Z]{3}", label["std_curr"]) else ""}
    omitted += [f"header.{name}" for name, value in header.items() if not value.strip()]
    if not label["tax_number"].strip():
        omitted.append("issuer.tax_id")
    items = label["detail"] or []
    taxes = [item for item in items if item["ifTax"]]
    lines = []
    if _are_lines_usable(items, total):
        amount_field, other_field = ("taxable_base", "line_total") if taxes else ("line_total", "taxable_base")
        omitted.append(f"lines.{other_field}")
        lines = [{"description": " ".join(item["content"].split()), amount_field: str(_parse_amount(item["amount"]))}
                 for item in items if not item["ifTax"]]
    else:
        omitted.append("lines")
    tax_total = _parse_amount(taxes[0]["amount"]) if len(taxes) == 1 else None
    if tax_total is None:
        omitted.append("totals.tax_total")
    reference = build_contract_document({
        "header": header, "issuer": {"name": " ".join(sellers[0].split()), "tax_id": label["tax_number"]},
        "lines": lines, "totals": {"tax_total": tax_total and str(tax_total), "grand_total": str(total)},
    }, has_contract_format=True)
    return reference, omitted, find_country_code(label["place"])
