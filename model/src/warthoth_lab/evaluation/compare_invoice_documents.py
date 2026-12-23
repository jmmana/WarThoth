"""Field, row and tax comparison of a prediction against its reference."""

from decimal import Decimal

from .compare_field_values import compare_field_values
from .match_line_rows import match_line_rows
from .match_tax_entries import match_tax_entries
from .select_object_items import select_object_items

_SECTION_FIELDS = {
    "header": ("number", "issue_date", "due_date", "currency", "purchase_order_reference"),
    "issuer": ("name", "tax_id"),
    "receiver": ("name", "tax_id"),
    "totals": ("subtotal", "discount_total", "charge_total", "tax_total", "withholding_total", "grand_total"),
}
_LINE_FIELDS = (
    "printed_line_number", "product_code", "description", "quantity", "unit",
    "unit_price", "discount", "taxable_base", "line_total",
)
_TAX_FIELDS = ("code", "rate", "taxable_base", "amount", "is_withholding")
_CRITICAL_FIELDS = {
    "header.number", "header.currency", "issuer.tax_id", "receiver.tax_id", "totals.subtotal",
    "totals.tax_total", "totals.withholding_total", "totals.grand_total",
    "lines.quantity", "lines.unit_price", "lines.taxable_base",
    *(f"{scope}.{name}" for scope in ("header_taxes", "lines.taxes") for name in _TAX_FIELDS),
}


def _compare_record(comparison: dict, scope: str, field_names: tuple, reference: dict, predicted: dict,
                    pointer: str | None, tolerance: Decimal) -> bool:
    """Record the outcome of each field and tell whether the critical ones are right."""
    is_right = True
    for name in field_names:
        field = f"{scope}.{name}" if scope else name
        expected, observed = reference.get(name), predicted.get(name)
        is_unreadable = pointer is not None and comparison["states"].get(f"{pointer}/{name}") == "unreadable"
        match_kind = None
        if expected is None and is_unreadable:
            kind = "unreadable_abstention" if observed is None else "unreadable_unsupported"
        elif expected is None and observed is None:
            continue
        elif expected is None:
            kind = "unsupported"
        elif observed is None:
            kind = "missing"
        else:
            match_kind = compare_field_values(name, expected, observed, tolerance)
            kind = match_kind or "wrong"
        comparison["outcomes"].append((field, kind))
        if kind not in ("exact", "normalized", "unreadable_abstention"):
            is_critical = field in _CRITICAL_FIELDS
            is_right = is_right and not is_critical
            comparison["errors"].append({
                "field": field, "kind": kind, "pointer": None if pointer is None else f"{pointer}/{name}",
                "reference": None if expected is None else str(expected),
                "predicted": None if observed is None else str(observed), "is_critical": is_critical,
            })
    return is_right


def _compare_taxes(comparison: dict, scope: str, reference_taxes: list, predicted_taxes: list,
                   pointer: str, tolerance: Decimal) -> bool:
    """Compare the taxes of one scope and tell whether all of them are right."""
    is_right = True
    for reference_index, predicted_index in match_tax_entries(reference_taxes, predicted_taxes):
        reference = {} if reference_index is None else reference_taxes[reference_index]
        predicted = {} if predicted_index is None else predicted_taxes[predicted_index]
        tax_pointer = None if reference_index is None else f"{pointer}/{reference_index}"
        if reference_index is None or predicted_index is None:
            kind = "extra_tax" if reference_index is None else "missing_tax"
            comparison["errors"].append({"field": scope, "kind": kind, "pointer": tax_pointer, "is_critical": True})
            is_right = False
        is_right &= _compare_record(comparison, scope, _TAX_FIELDS, reference, predicted, tax_pointer, tolerance)
    return is_right


def compare_invoice_documents(reference: dict, predicted: dict, tolerance: Decimal = Decimal(0)) -> dict:
    """Compare two extractions and return field outcomes, errors and row counts."""
    comparison = {"states": reference.get("field_states") or {}, "outcomes": [], "errors": []}
    _compare_record(comparison, "", ("family",), reference, predicted, "", tolerance)
    for section, field_names in _SECTION_FIELDS.items():
        observed = predicted.get(section)
        _compare_record(comparison, section, field_names, reference.get(section) or {},
                        observed if isinstance(observed, dict) else {}, f"/{section}", tolerance)
    _compare_taxes(comparison, "header_taxes", select_object_items(reference, "header_taxes"),
                   select_object_items(predicted, "header_taxes"), "/header_taxes", tolerance)
    reference_rows = select_object_items(reference, "lines")
    predicted_rows = select_object_items(predicted, "lines")
    complete_count = 0
    for reference_index, predicted_index in match_line_rows(reference_rows, predicted_rows):
        expected = {} if reference_index is None else reference_rows[reference_index]
        observed = {} if predicted_index is None else predicted_rows[predicted_index]
        pointer = None if reference_index is None else f"/lines/{reference_index}"
        is_paired = reference_index is not None and predicted_index is not None
        if not is_paired:
            kind = "extra_row" if reference_index is None else "missing_row"
            comparison["errors"].append({"field": "lines", "kind": kind, "pointer": pointer, "is_critical": True})
        has_right_fields = _compare_record(comparison, "lines", _LINE_FIELDS, expected, observed, pointer, tolerance)
        has_right_taxes = _compare_taxes(
            comparison, "lines.taxes", select_object_items(expected, "taxes"),
            select_object_items(observed, "taxes"), f"{pointer}/taxes", tolerance)
        complete_count += is_paired and has_right_fields and has_right_taxes
    return {
        "outcomes": comparison["outcomes"],
        "errors": comparison["errors"],
        "rows": {"complete": complete_count, "reference": len(reference_rows), "predicted": len(predicted_rows)},
    }
