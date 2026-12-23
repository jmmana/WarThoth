"""Reading of the country sent with an invoice."""

import re


def parse_country_code(text: str) -> str:
    """Return the two-letter ISO 3166 code in capitals, or raise ValueError."""
    code = text.strip().upper()
    if not re.fullmatch("[A-Z]{2}", code):
        raise ValueError("country must be a two-letter code, such as CO")
    return code
