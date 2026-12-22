"""Taxes of one scope against the ones read."""

from ..evaluation.match_tax_entries import match_tax_entries
from .render_comparison_cell import render_comparison_cell

_COLUMNS = (("code", "Código"), ("rate", "Tarifa"), ("taxable_base", "Base"), ("amount", "Valor"),
            ("is_withholding", "Retención"))


def render_tax_comparison(expected_taxes: list, observed_taxes: list, errors: dict[str, dict],
                          pointer: str | None) -> str:
    """Render the taxes paired as the evaluator pairs them."""
    if not expected_taxes and not observed_taxes:
        return '<span class="empty">—</span>'
    columns = [(name, label) for name, label in _COLUMNS
               if any(tax.get(name) not in (None, False) for tax in expected_taxes + observed_taxes)]
    body = []
    for expected_index, observed_index in match_tax_entries(expected_taxes, observed_taxes):
        expected = {} if expected_index is None else expected_taxes[expected_index]
        observed = {} if observed_index is None else observed_taxes[observed_index]
        note = "✗ de más" if expected_index is None else "✗ falta" if observed_index is None else ""
        cells = []
        for name, _ in columns:
            is_located = pointer is not None and expected_index is not None
            error = errors.get(f"{pointer}/{expected_index}/{name}") if is_located else None
            is_wrong = error is not None or (not is_located and observed.get(name) is not None)
            cells.append(render_comparison_cell(expected.get(name), observed.get(name), is_wrong,
                                                bool(error and error["is_critical"]) or not is_located))
        body.append(f'<tr><th scope="row">{note}</th>{"".join(cells)}</tr>')
    head = "".join(f"<th>{label}</th>" for _, label in columns)
    return f'<table class="taxes"><thead><tr><th></th>{head}</tr></thead><tbody>{"".join(body)}</tbody></table>'
