"""Completion of a partly annotated document with the fields its teachers agree on."""

import copy
from decimal import Decimal

from ..evaluation.check_invoice_arithmetic import check_invoice_arithmetic
from ..evaluation.match_line_rows import match_line_rows
from .get_unit_value import get_unit_value
from .is_same_value import is_same_value
from .is_unit_known import is_unit_known
from .list_line_fields import list_line_fields
from .list_scalar_units import list_scalar_units

_ROUNDING = Decimal(1)
_AMOUNT_UNITS = ("header_taxes", "totals.", "lines")


def _add_agreed_lines(reference: dict, omitted: list[str], consensus: dict) -> list[str]:
    """Write the agreed line fields into the reference and return their names."""
    if consensus["lines"] is None:
        return []
    missing = [field for field in list_line_fields() if not is_unit_known(f"lines.{field}", omitted)]
    if "lines" in omitted:
        rows = [(line, {field: [] if field == "taxes" else None for field in list_line_fields()})
                for line in consensus["lines"]]
        reference["lines"] = [row for _, row in rows]
    else:
        pairs = match_line_rows(reference["lines"], consensus["lines"])
        if any(None in pair for pair in pairs):
            return []
        rows = [(consensus["lines"][other], reference["lines"][one]) for one, other in pairs]
        known = [field for field in consensus["line_fields"] if field not in missing]
        # The annotation has the last word: lines that contradict it are not the same lines.
        if not known or not all(is_same_value(field, row[field], line[field])
                                for line, row in rows for field in known):
            return []
    added = [field for field in missing if field in consensus["line_fields"]]
    for line, row in rows:
        row.update({field: copy.deepcopy(line[field]) for field in added})
    return [f"lines.{field}" for field in added]


def complete_training_row(row: dict, consensus: dict) -> dict:
    """Return the row with the agreed fields added and marked; annotated values never change."""
    omitted = list(row.get("omitted_fields", ()))
    completed = copy.deepcopy(row)
    units = [unit for unit in list_scalar_units() if not is_unit_known(unit, omitted) and unit in consensus["scalars"]]
    for unit in units:
        parent, _, name = unit.rpartition(".")
        (completed["reference"][parent] if parent else completed["reference"])[name] = copy.deepcopy(
            consensus["scalars"][unit])
    units += _add_agreed_lines(completed["reference"], omitted, consensus)
    checks = check_invoice_arithmetic(completed["reference"], _ROUNDING)
    # Lines without any annotation need a printed subtotal or total that confirms them.
    is_unconfirmed = "lines" in omitted and any(unit.startswith("lines.") for unit in units) and not any(
        check["status"] == "passed" and check["name"] in ("/totals/subtotal", "/totals/grand_total")
        for check in checks)
    if is_unconfirmed or any(check["status"] == "failed" for check in checks):
        # Amounts that do not add up are not taught, so the original ones come back.
        units = [unit for unit in units if not unit.startswith(_AMOUNT_UNITS)]
        for name in ("lines", "header_taxes", "totals"):
            completed["reference"][name] = copy.deepcopy(row["reference"][name])
    every_unit = [*list_scalar_units(), *(f"lines.{field}" for field in list_line_fields())]
    remaining = [unit for unit in every_unit if not is_unit_known(unit, omitted) and unit not in units]
    # A partly annotated tax keeps its own omissions, and lines nobody agreed on stay out whole.
    partial = [name for name in omitted if any(name.startswith(f"{unit}.") for unit in every_unit)]
    remaining = [unit for unit in remaining if not any(name.startswith(f"{unit}.") for name in partial)]
    remaining += [name for name in partial if not any(name.startswith(f"{unit}.") for unit in units)]
    if "lines" in omitted and not any(unit.startswith("lines.") for unit in units):
        remaining = [unit for unit in remaining if not unit.startswith("lines.")] + ["lines"]
    # The contract code does not keep the printed name of a foreign tax.
    remaining += [f"{unit}.name" for unit in ("header_taxes", "lines.taxes") if unit in units]
    return completed | {"omitted_fields": remaining, "teacher_fields": units}
