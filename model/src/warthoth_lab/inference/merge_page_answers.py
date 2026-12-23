"""Union of the standard answers given for each page of one invoice."""

from ..evaluation.normalize_text import normalize_text

_FIRST_WINS = ("issuer", "receiver", "country_fields")
# A real line prints some of these; a note or a tax summary taken for a line prints none.
_LINE_EVIDENCE = ("quantity", "unit_price", "total", "product_code")


def _fill_gaps(target: dict, source: object, is_last_first: bool = False) -> None:
    """Copy the values the target lacks, or every value printed later when the last page rules."""
    for name, value in source.items() if isinstance(source, dict) else ():
        if name not in target or (value is not None and (is_last_first or target[name] is None)):
            target[name] = value


def _is_other_party(target: dict, source: object) -> bool:
    """Tell whether two pages name different companies, whose values must never be mixed."""
    names = [party.get("name") if isinstance(party, dict) else None for party in (target, source)]
    return None not in names and normalize_text(names[0]) != normalize_text(names[1])


def _list_lines(answer: dict) -> list[dict]:
    """List the lines of an answer that are objects."""
    lines = answer.get("lines")
    return [line for line in lines if isinstance(line, dict)] if isinstance(lines, list) else []


def _has_evidence(line: dict) -> bool:
    """Tell whether a line prints anything besides its description and base."""
    return any(line.get(name) is not None for name in _LINE_EVIDENCE)


def merge_page_answers(answers: list[dict]) -> dict:
    """Join the pages: identity from the first page that prints it, totals from the last, lines from all."""
    merged: dict = {"lines": []}
    for answer in answers:
        lines = _list_lines(answer)
        # When earlier lines have quantities or codes, one without them is not part of the table.
        if any(_has_evidence(line) for line in merged["lines"]):
            lines = [line for line in lines if _has_evidence(line)]
        merged["lines"] += lines
        for name, value in answer.items():
            if name in _FIRST_WINS or name == "totals":
                target = merged.setdefault(name, {})
                if not _is_other_party(target, value):
                    _fill_gaps(target, value, is_last_first=name == "totals")
            elif name == "taxes":
                printed = [tax for tax in value if isinstance(tax, dict) and tax.get("amount") is not None
                           ] if isinstance(value, list) else []
                merged[name] = printed or merged.get(name) or []
            elif name != "lines" and merged.get(name) is None:
                merged[name] = value
    return merged
