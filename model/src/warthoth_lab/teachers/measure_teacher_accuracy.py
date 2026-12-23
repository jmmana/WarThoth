"""Accuracy of the teachers on the fields whose answer is already known."""

from collections import defaultdict

from ..evaluation.match_line_rows import match_line_rows
from .get_unit_value import get_unit_value
from .is_same_value import is_same_value
from .is_unit_known import is_unit_known
from .list_line_fields import list_line_fields
from .list_scalar_units import list_scalar_units


def _list_known_pairs(row: dict, document: dict) -> list[tuple[str, bool]]:
    """List every annotated field with whether the document has the same value."""
    reference, omitted = row["reference"], row.get("omitted_fields", ())
    results = [(unit, is_same_value(unit, get_unit_value(reference, unit), get_unit_value(document, unit)))
               for unit in list_scalar_units() if is_unit_known(unit, omitted)]
    fields = [f"lines.{field}" for field in list_line_fields()]
    fields = [name.split(".")[1] for name in fields if is_unit_known(name, omitted)]
    for one, other in match_line_rows(reference["lines"], document["lines"]) if fields else []:
        results += [(f"lines.{field}", None not in (one, other) and is_same_value(
            field, reference["lines"][one][field], document["lines"][other][field])) for field in fields]
    return results


def _build_agreed_document(consensus: dict) -> tuple[dict, list[str]]:
    """Return a document with the agreed fields and the names of the fields it lacks."""
    document = {"family": None, "header": {}, "issuer": {}, "receiver": {}, "header_taxes": [], "totals": {},
                "lines": consensus["lines"] or []}
    missing = [unit for unit in list_scalar_units() if unit not in consensus["scalars"]]
    for unit, value in consensus["scalars"].items():
        parent, _, name = unit.rpartition(".")
        (document[parent] if parent else document)[name] = value
    return document, missing + [f"lines.{field}" for field in list_line_fields()
                                if field not in consensus["line_fields"]]


def measure_teacher_accuracy(rows: list[dict], proposals: dict[str, dict[str, dict]],
                             consensus: dict[str, dict]) -> dict[str, dict[str, list[int]]]:
    """Count right and answered known fields per teacher and for their agreement, by field."""
    counts: dict[str, dict[str, list[int]]] = defaultdict(lambda: defaultdict(lambda: [0, 0]))

    def add_results(name: str, results: list[tuple[str, bool]]) -> None:
        """Add the results of one document."""
        for unit, is_right in results:
            counts[name][unit][0] += is_right
            counts[name][unit][1] += 1

    for row in rows:
        for name, documents in proposals.items():
            if row["id"] in documents:
                add_results(name, _list_known_pairs(row, documents[row["id"]]))
        if row["id"] in consensus:
            document, missing = _build_agreed_document(consensus[row["id"]])
            known = {**row, "omitted_fields": [*row.get("omitted_fields", ()), *missing]}
            add_results("agreement", _list_known_pairs(known, document))
    return {name: {unit: list(values) for unit, values in units.items()} for name, units in counts.items()}
