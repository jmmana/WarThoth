"""Single rounding rule for every amount of a document."""

from decimal import ROUND_HALF_UP, Decimal


def compute_rounded_amount(value: Decimal, places: int) -> Decimal:
    """Round a value half up to a number of decimal places."""
    return value.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
