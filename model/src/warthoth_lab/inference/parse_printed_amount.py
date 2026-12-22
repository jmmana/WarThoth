"""Conversion of printed amounts to contract decimals."""

import re
from decimal import Decimal


def parse_printed_amount(value: object, is_rate: bool = False) -> str | None:
    """Return a contract decimal; a lone separator before three digits means thousands, except in rates."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, Decimal)):
        return format(value, "f") if isinstance(value, Decimal) else str(value)
    text = re.sub(r"[^0-9.,\-]", "", str(value)).strip(".,")
    if not re.fullmatch(r"-?[0-9][0-9.,]*", text):
        return None
    separators = [character for character in text if character in ".,"]
    if separators:
        last = separators[-1]
        whole, _, fraction = text.rpartition(last)
        is_grouping = separators.count(last) > 1 or (not is_rate and len(separators) == 1 and len(fraction) == 3
                                                     and whole.lstrip("-") != "0")
        whole = re.sub(r"[.,]", "", whole)
        text = whole + fraction if is_grouping else f"{whole}.{fraction}"
    sign, digits = ("-", text[1:]) if text.startswith("-") else ("", text)
    whole, dot, fraction = digits.partition(".")
    return f"{sign}{whole.lstrip('0') or '0'}{dot}{fraction}"
