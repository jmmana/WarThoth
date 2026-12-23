"""Exact reading of an amount."""

from decimal import Decimal


def read_decimal(value: str | None) -> Decimal | None:
    """Turn a decimal string of a result into Decimal; a missing value stays None, floats are refused."""
    if value is None:
        return None
    if not isinstance(value, str):
        raise TypeError("Amounts must be decimal strings.")
    return Decimal(value)
