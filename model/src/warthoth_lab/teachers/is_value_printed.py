"""Check of a proposed value against an independent transcription."""

import re

from ..evaluation.normalize_text import normalize_text
from ..evaluation.parse_decimal_value import parse_decimal_value
from ..inference.list_amount_forms import list_amount_forms

# These are written in another form than the printed one, so the page text cannot confirm them.
_CODED_FIELDS = ("family", "issue_date", "due_date", "currency")


def _reduce_text(value: object) -> str:
    """Keep only letters and digits of the normalized text."""
    return "".join(character for character in normalize_text(value) if character.isalnum())


def is_value_printed(unit: str, value: object, reading: str) -> bool:
    """Tell whether the transcription holds the value; absent and coded values are not checked."""
    name = unit.split(".")[-1]
    if value is None or name in _CODED_FIELDS:
        return True
    if isinstance(value, list):
        return all(is_value_printed(field, tax[field], reading) for tax in value
                   for field in ("rate", "taxable_base", "amount"))
    is_amount = unit.startswith("totals.") or name in (
        "quantity", "unit_price", "discount", "taxable_base", "line_total", "rate", "amount")
    if is_amount and parse_decimal_value(value) is not None:
        numbers = {re.sub(r"[^0-9]", "", item) for item in re.findall(r"[0-9][0-9.,'’]*", reading)}
        return bool(list_amount_forms(value) & numbers)
    reduced = _reduce_text(value)
    return bool(reduced) and reduced in _reduce_text(reading)
