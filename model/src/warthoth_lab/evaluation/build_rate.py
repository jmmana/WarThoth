"""Rates that always carry their numerator and denominator."""


def build_rate(numerator: int, denominator: int) -> dict:
    """Build a rate; a zero denominator gives a null value."""
    value = numerator / denominator if denominator else None
    return {"numerator": numerator, "denominator": denominator, "value": value}
