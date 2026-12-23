"""Decimal strings valid for the contract."""

import re

_XML_DECIMAL = re.compile(r"([+-]?)([0-9]*)(\.[0-9]*)?")


def format_decimal(text: str | None, should_trim_zeros: bool = False) -> str | None:
    """Return an XML number as a contract decimal string without using floats, or None."""
    match = _XML_DECIMAL.fullmatch((text or "").strip())
    if not match or not any(character.isdigit() for character in match.group(0)):
        return None
    sign, integer_part, fraction = match.groups()
    integer_part = integer_part.lstrip("0") or "0"
    fraction = (fraction or "")[1:]
    if should_trim_zeros:
        fraction = fraction.rstrip("0")
    number = f"{integer_part}.{fraction}" if fraction else integer_part
    return f"-{number}" if sign == "-" and number.strip("0.") else number
