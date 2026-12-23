"""Conversion of one label of the WildReceipt dataset."""

import re
from decimal import Decimal

from ..inference.build_contract_document import build_contract_document
from ..inference.parse_printed_amount import parse_printed_amount
from ..inference.parse_printed_date import parse_printed_date

# The dataset writes names without spaces and does not say which price belongs to which product.
_NEVER_ANNOTATED = ["family", "header.number", "header.due_date", "header.currency", "header.purchase_order_reference",
                    "issuer", "receiver", "lines", "header_taxes", "totals.discount_total", "totals.charge_total",
                    "totals.withholding_total"]
_DATE, _SUBTOTAL, _TAX, _TIP, _TOTAL = 7, 17, 19, 21, 23
_MONTHS = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec")


def _read_date(text: str) -> str | None:
    """Return the ISO date when only one reading is possible."""
    if match := re.fullmatch(r"(20\d\d)[-/.](\d\d?)[-/.](\d\d?)", text):
        year, month, day = (int(part) for part in match.groups())
    elif match := re.fullmatch(r"(\d\d?)[-/.]?([A-Za-z]{3})[a-z]*[-/.,']*(20\d\d)", text):
        day, month, year = int(match[1]), (*_MONTHS, match[2].lower()).index(match[2].lower()) + 1, int(match[3])
    elif match := re.fullmatch(r"(\d\d?)[-/.](\d\d?)[-/.](20\d\d)", text):
        first, second, year = (int(part) for part in match.groups())
        if min(first, second) > 12 or (max(first, second) <= 12 and first != second):
            return None
        month, day = sorted((first, second))
    else:
        return None
    return parse_printed_date(f"{year}-{month:02d}-{day:02d}")


def _read_single_amount(texts: list[str]) -> Decimal | None:
    """Return the amount when every annotation prints the same one, with cents."""
    amounts = {parse_printed_amount(text) if re.search(r"\d[.,]\d\d\D*$", text) else None for text in texts}
    return Decimal(amounts.pop()) if len(amounts) == 1 and None not in amounts else None


def convert_wildreceipt_label(annotations: list[dict]) -> tuple[dict, list[str]] | None:
    """Return the contract reference and its unannotated fields, or None without a clear total."""
    texts = {}
    for annotation in annotations:
        texts.setdefault(annotation["label"], []).append(annotation["text"].strip())
    total, subtotal, tax = (_read_single_amount(texts.get(label, [])) for label in (_TOTAL, _SUBTOTAL, _TAX))
    if not total or total <= 0:
        return None
    # The amounts are kept only when they explain the total, which also discards wrong transcriptions.
    if subtotal is None or tax is None or _TIP in texts or abs(subtotal + tax - total) > Decimal("0.02"):
        subtotal = tax = None
    dates = {_read_date(text) for text in texts.get(_DATE, [])}
    date = dates.pop() if len(dates) == 1 else None
    omitted = list(_NEVER_ANNOTATED) + ([] if date else ["header.issue_date"])
    omitted += [] if subtotal is not None else ["totals.subtotal", "totals.tax_total"]
    reference = build_contract_document({"header": {"issue_date": date}, "totals": {
        "grand_total": str(total), **({"subtotal": str(subtotal), "tax_total": str(tax)} if subtotal is not None else {}),
    }}, has_contract_format=True)
    return (reference, omitted) if subtotal is not None or date else None
