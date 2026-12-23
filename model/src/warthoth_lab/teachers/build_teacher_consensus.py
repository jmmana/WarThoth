"""Agreement of two teachers, confirmed by the transcription of a third one."""

from ..evaluation.match_line_rows import match_line_rows
from .get_unit_value import get_unit_value
from .is_same_value import is_same_value
from .is_value_printed import is_value_printed
from .list_line_fields import list_line_fields
from .list_scalar_units import list_scalar_units

# Practically every invoice prints these, so two empty answers mean that both teachers missed the value.
_ALWAYS_PRINTED = ("header.number", "header.issue_date", "issuer.name", "totals.grand_total")


def _is_agreed(unit: str, first: object, second: object, reading: str) -> bool:
    """Tell whether both values are the same and the page shows them."""
    if first is None and unit in _ALWAYS_PRINTED:
        return False
    return is_same_value(unit, first, second) and is_value_printed(unit, first, reading)


def build_teacher_consensus(first: dict, second: dict, reading: str) -> dict:
    """Return the agreed single fields, the lines and the line fields agreed in every line.

    Lines are None unless both teachers found the same number of them and agree on what identifies each one.
    """
    scalars = {unit: get_unit_value(first, unit) for unit in list_scalar_units()
               if _is_agreed(unit, get_unit_value(first, unit), get_unit_value(second, unit), reading)}
    consensus = {"scalars": scalars, "lines": None, "line_fields": []}
    pairs = match_line_rows(first["lines"], second["lines"])
    if not pairs or any(None in pair for pair in pairs):
        return consensus
    rows = [(first["lines"][one], second["lines"][other]) for one, other in pairs]
    agreed = [field for field in list_line_fields()
              if all(_is_agreed(field, one[field], other[field], reading) for one, other in rows)]
    if "description" in agreed and {"line_total", "taxable_base"} & set(agreed):
        consensus |= {"lines": [one for one, _ in rows], "line_fields": agreed}
    return consensus
