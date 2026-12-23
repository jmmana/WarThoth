"""Strict parsing of printed amounts into Decimal."""

import re
from decimal import Decimal

_DECIMAL_PATTERN = re.compile(r"-?(0|[1-9][0-9]*)(\.[0-9]+)?")


def parse_decimal_value(value: object) -> Decimal | None:
    """Return the value as a Decimal, or None when it is not a contract decimal."""
    if isinstance(value, str) and _DECIMAL_PATTERN.fullmatch(value):
        return Decimal(value)
    return None
