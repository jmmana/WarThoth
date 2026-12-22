"""Numbers printed on a page."""

import re
from decimal import Decimal

_TOKEN = re.compile(r"(?<![\d.,])\d+(?:[.,'’]\d+)*")
_FORMATS = (
    # Colombian: dot or apostrophe for thousands, comma for decimals.
    (re.compile(r"(\d{1,3}(?:[.'’]\d{3})+|\d+)(?:,(\d+))?"), ".'’"),
    # US: comma for thousands, point for decimals.
    (re.compile(r"(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?"), ","),
)


def collect_visible_numbers(text: str) -> set[Decimal]:
    """Return every unsigned value that a printed number can mean in Colombian or US format."""
    numbers: set[Decimal] = set()
    for token in _TOKEN.findall(text):
        for pattern, thousands_marks in _FORMATS:
            match = pattern.fullmatch(token)
            if match:
                integer_part = "".join(character for character in match[1] if character not in thousands_marks)
                numbers.add(Decimal(f"{integer_part}.{match[2] or '0'}"))
    return numbers
