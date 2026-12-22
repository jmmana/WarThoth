"""Conversion of printed dates to ISO dates."""

import re
from datetime import date


def parse_printed_date(value: object) -> str | None:
    """Return an ISO date from year-first or day-first numeric text, or None."""
    text = str(value or "")
    match = re.search(r"\b([0-9]{4})[-/.]([0-9]{1,2})[-/.]([0-9]{1,2})\b", text)
    parts = match.groups() if match else None
    if parts is None:
        match = re.search(r"\b([0-9]{1,2})[-/.]([0-9]{1,2})[-/.]([0-9]{4})\b", text)
        parts = match.groups()[::-1] if match else None
    try:
        return date(*map(int, parts)).isoformat() if parts else None
    except ValueError:
        return None
