"""ISO dates valid for the contract."""

import re
from datetime import date


def format_date(text: str | None) -> str | None:
    """Return the date of an XML date value, dropping any time zone, or None when invalid."""
    match = re.match(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text or "")
    if not match:
        return None
    try:
        return date.fromisoformat(match.group(0)).isoformat()
    except ValueError:
        return None
