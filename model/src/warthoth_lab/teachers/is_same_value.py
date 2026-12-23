"""Strict comparison of the values that two sources give to one field."""

from decimal import Decimal

from ..evaluation.compare_field_values import compare_field_values

_TAX_FIELDS = ("code", "rate", "taxable_base", "amount")


def is_same_value(unit: str, first: object, second: object) -> bool:
    """Tell whether two values are the same apart from format; two absent values are the same."""
    if isinstance(first, list) and isinstance(second, list):
        return len(first) == len(second) and all(
            is_same_value(name, one[name], other[name]) for one, other in zip(first, second) for name in _TAX_FIELDS)
    if first is None or second is None:
        return first is second
    return compare_field_values(unit.split(".")[-1], first, second, Decimal(0)) is not None
