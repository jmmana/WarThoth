"""Dates printed on a page."""

import re
from datetime import date

_MONTHS = {
    name: number
    for number, names in enumerate(
        (
            "ene enero jan january",
            "feb febrero february",
            "mar marzo march",
            "abr abril apr april",
            "may mayo",
            "jun junio june",
            "jul julio july",
            "ago agosto aug august",
            "sep sept septiembre setiembre september",
            "oct octubre october",
            "nov noviembre november",
            "dic diciembre dec december",
        ),
        start=1,
    )
    for name in names.split()
}
_MONTH = "(" + "|".join(sorted(_MONTHS, key=len, reverse=True)) + r")\b\.?"
_SEPARATOR = r"(?:\s*[-/.,]\s*|\s+(?:de\s+|del\s+)?)"
_YEAR_FIRST = re.compile(r"(?<!\d)(\d{4})([-/.])(\d{1,2})\2(\d{1,2})(?!\d)")
_YEAR_LAST = re.compile(r"(?<![\d.,])(\d{1,2})([-/.])(\d{1,2})\2(\d{4}|\d{2})(?![\d.,]\d|\d)")
_DAY_MONTH_NAME = re.compile(rf"(?<!\d)(\d{{1,2}}){_SEPARATOR}{_MONTH}{_SEPARATOR}(\d{{4}}|\d{{2}})(?!\d)")
_MONTH_NAME_DAY = re.compile(rf"\b{_MONTH}{_SEPARATOR}(\d{{1,2}}){_SEPARATOR}(\d{{4}})(?!\d)")
_YEAR_MONTH_NAME = re.compile(rf"(?<!\d)(\d{{4}}){_SEPARATOR}{_MONTH}{_SEPARATOR}(\d{{1,2}})(?!\d)")


def collect_visible_dates(normalized_text: str) -> tuple[set[str], str]:
    """Return the ISO dates read from normalized text and that text without them."""
    dates: set[str] = set()

    def add_date(year: str | int, month: str | int, day: str | int) -> None:
        """Keep the date when it exists."""
        full_year = int(year) + (2000 if len(str(year)) == 2 else 0)
        try:
            dates.add(date(full_year, int(month), int(day)).isoformat())
        except ValueError:
            pass

    readers = (
        (_YEAR_FIRST, lambda match: [(match[1], match[3], match[4])]),
        # Day first and month first are both accepted.
        (_YEAR_LAST, lambda match: [(match[4], match[3], match[1]), (match[4], match[1], match[3])]),
        (_DAY_MONTH_NAME, lambda match: [(match[3], _MONTHS[match[2]], match[1])]),
        (_MONTH_NAME_DAY, lambda match: [(match[3], _MONTHS[match[1]], match[2])]),
        (_YEAR_MONTH_NAME, lambda match: [(match[1], _MONTHS[match[2]], match[3])]),
    )
    remaining_text = normalized_text
    for pattern, read_parts in readers:
        for match in pattern.finditer(remaining_text):
            for parts in read_parts(match):
                add_date(*parts)
        remaining_text = pattern.sub(" | ", remaining_text)
    return dates, remaining_text
