"""Share of the reference values that appear in a plain transcription."""

import re

from ..evaluation.normalize_text import normalize_text


def _reduce_text(value: object) -> str:
    """Keep only letters and digits of the normalized text."""
    return "".join(character for character in normalize_text(value) if character.isalnum())


def _list_amount_forms(value: str) -> set[str]:
    """List the digit strings under which an amount can be printed."""
    whole, _, fraction = value.lstrip("-").partition(".")
    forms = {whole + fraction, whole + fraction.ljust(2, "0")}
    return forms | {whole} if not fraction.strip("0") else forms


def compute_reading_recall(reference: dict, text: str) -> dict[str, list[int]]:
    """Count found and expected values per kind; amounts must match a whole printed number."""
    reduced = _reduce_text(text)
    numbers = {re.sub(r"[^0-9]", "", item) for item in re.findall(r"[0-9][0-9.,'’]*", text)}
    totals, lines = reference["totals"], reference["lines"]
    checks = {
        "number": [_reduce_text(reference["header"]["number"] or "") in reduced],
        "tax_id": [_reduce_text(party["tax_id"]) in reduced
                   for party in (reference["issuer"], reference["receiver"]) if party["tax_id"]],
        "totals": [bool(_list_amount_forms(value) & numbers) for value in totals.values() if value],
        "line_amounts": [bool(_list_amount_forms(line[name]) & numbers) for line in lines
                         for name in ("unit_price", "taxable_base", "line_total") if line[name]],
        "descriptions": [_reduce_text(line["description"]) in reduced for line in lines if line["description"]],
    }
    return {kind: [sum(found), len(found)] for kind, found in checks.items()}
