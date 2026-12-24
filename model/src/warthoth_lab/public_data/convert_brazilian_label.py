"""Conversion of the tagged words of one Brazilian receipt, keeping only values that check themselves."""

import re

from .build_certain_date import build_certain_date
from .build_unlabelled_document import build_unlabelled_document
from .is_cnpj_valid import is_cnpj_valid

_AMOUNT = re.compile(r"(?:R\$)?(\d+)[.,](\d{2})")


def _read_amounts(tokens: list[str]) -> list[str]:
    """Return every token that is an amount, in contract format."""
    return [f"{match[1]}.{match[2]}" for match in map(_AMOUNT.fullmatch, tokens) if match]


def convert_brazilian_label(tokens: list[str], tags: list[str]) -> tuple[dict, list[str]] | None:
    """Return the reference and its unannotated fields, or None without a total that is printed twice.

    The words come from optical reading, so a value is kept only when its digits or a repetition confirm it.
    """
    tagged = {name: [token for token, tag in zip(tokens, tags) if tag == name] for name in ("cnpj", "data", "total")}
    totals = set(_read_amounts(tagged["total"]))
    if len(totals) != 1 or _read_amounts(tokens).count(next(iter(totals))) < 2:
        return None
    values = {"totals.grand_total": totals.pop()}
    for token in tagged["cnpj"]:
        number = re.search(r"\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}", token)
        if number and is_cnpj_valid(re.sub(r"\D", "", number[0])):
            values["issuer.tax_id"] = number[0]
    for token in tagged["data"]:
        date = re.match(r"(\d{2})/(\d{2})/(20\d{2}|\d{2})(?!\d)", token)
        if date and (certain := build_certain_date(*map(int, date.groups()))):
            values["header.issue_date"] = certain
    return build_unlabelled_document(values)
