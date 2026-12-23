"""Digit strings under which an amount can be printed."""


def list_amount_forms(value: str) -> set[str]:
    """List the digit strings under which a contract decimal can be printed."""
    whole, _, fraction = value.lstrip("-").partition(".")
    forms = {whole + fraction, whole + fraction.ljust(2, "0")}
    return forms | {whole} if not fraction.strip("0") else forms
