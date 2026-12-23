"""Exact and normalized comparison of one field."""

from decimal import Decimal

from .compare_tax_identifiers import compare_tax_identifiers
from .normalize_text import normalize_text
from .parse_decimal_value import parse_decimal_value

_MONEY_FIELDS = {
    "unit_price", "discount", "taxable_base", "line_total", "amount", "subtotal",
    "discount_total", "charge_total", "tax_total", "withholding_total", "grand_total",
}
_NUMBER_FIELDS = _MONEY_FIELDS | {"quantity", "rate"}


def compare_field_values(field_name: str, reference: object, predicted: object, tolerance: Decimal) -> str | None:
    """Return "exact", "normalized" or None for two present values."""
    if type(reference) is type(predicted) and reference == predicted:
        return "exact"
    if field_name == "is_withholding":
        return None
    if field_name in _NUMBER_FIELDS:
        expected, observed = parse_decimal_value(reference), parse_decimal_value(predicted)
        allowed = tolerance if field_name in _MONEY_FIELDS else Decimal(0)
        is_close = expected is not None and observed is not None and abs(expected - observed) <= allowed
        return "normalized" if is_close else None
    if not isinstance(reference, str) or not isinstance(predicted, str):
        return None
    if field_name == "tax_id":
        return "normalized" if compare_tax_identifiers(reference, predicted) else None
    return "normalized" if normalize_text(reference) == normalize_text(predicted) else None
