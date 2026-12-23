"""Conversion of printed amounts to contract decimals."""

import re
from decimal import Decimal

from ..evaluation.parse_decimal_value import parse_decimal_value


def parse_printed_amount(value: object, is_rate: bool = False, has_contract_format: bool = False) -> str | None:
    """Return a contract decimal; a lone separator before three digits means thousands, except in rates.

    A trained model writes contract decimals, so with has_contract_format those are kept as they are.
    """
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, Decimal):
        # An absurd exponent would expand into a huge string.
        return format(value, "f") if value.is_finite() and abs(value.adjusted()) < 30 else None
    if isinstance(value, int):
        return str(value)
    if has_contract_format and parse_decimal_value(value) is not None:
        return value
    text = re.sub(r"[^0-9.,\-]", "", str(value)).strip(".,")
    if re.fullmatch(r"\s*\(.*\)\s*", str(value)) and not text.startswith("-"):
        text = f"-{text}"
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
