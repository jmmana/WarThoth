"""Date of three printed numbers, only when day and month cannot be swapped."""

import datetime


def build_certain_date(day: int, month: int, year: int) -> str | None:
    """Return the ISO date of a day-first or month-first print already put in order, or None when it is doubtful."""
    if day <= 12 and day != month:
        return None
    try:
        return datetime.date(year if year > 99 else 2000 + year, month, day).isoformat()
    except ValueError:
        return None
