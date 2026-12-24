"""Conversion of the fields of one SROIE receipt, keeping only what its own text prints."""

import re

from .build_certain_date import build_certain_date
from .build_unlabelled_document import build_unlabelled_document

_MONTHS = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")


def _join_text(text: str) -> str:
    """Keep only letters and digits, so line breaks and punctuation do not hide a value."""
    return re.sub(r"[^0-9A-Z]", "", text.upper())


def _read_date(text: str) -> str | None:
    """Read a day-first date such as 25/12/2018, 25-12-18 or 14 MAR 2018, or a year-first one."""
    if year_first := re.fullmatch(r"(20\d{2})[-/](\d{2})[-/](\d{2})", text):
        year, month, day = map(int, year_first.groups())
        return build_certain_date(day, month, year) if day > 12 else None
    if named := re.fullmatch(r"(\d{1,2})[ -]([A-Z]{3})[ -](\d{4}|\d{2})", text.upper()):
        if named[2] not in _MONTHS:
            return None
        day, month, year = int(named[1]), _MONTHS.index(named[2]) + 1, int(named[3])
        # A month written with letters cannot be taken for the day.
        return f"{year if year > 99 else 2000 + year:04d}-{month:02d}-{day:02d}" if 1 <= day <= 28 else (
            build_certain_date(day, month, year))
    numbers = re.fullmatch(r"(\d{1,2})([-/.])(\d{1,2})\2(\d{4}|\d{2})", text)
    return build_certain_date(int(numbers[1]), int(numbers[3]), int(numbers[4])) if numbers else None


def convert_sroie_entities(entities: dict, words: list[str]) -> tuple[dict, list[str]] | None:
    """Return the reference and its unannotated fields, or None without a printed company and total."""
    printed = _join_text(" ".join(words))
    company = " ".join(str(entities.get("company") or "").split())
    total = re.fullmatch(r"(?:RM|\$)?\s*(\d{1,3}(?:,\d{3})*|\d+)(\.\d{2})", str(entities.get("total") or "").strip())
    if not company or not total or _join_text(company) not in printed or _join_text(total[0]) not in printed:
        return None
    values = {"issuer.name": company, "totals.grand_total": total[1].replace(",", "") + total[2]}
    date_text = str(entities.get("date") or "").strip()
    if date_text and _join_text(date_text) in printed and (date := _read_date(date_text)):
        values["header.issue_date"] = date
    return build_unlabelled_document(values)
