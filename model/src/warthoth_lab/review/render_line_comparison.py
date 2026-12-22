"""Line items of the reference against the ones read."""

from ..evaluation.match_line_rows import match_line_rows
from ..evaluation.select_object_items import select_object_items
from .render_comparison_cell import render_comparison_cell
from .render_tax_comparison import render_tax_comparison

_COLUMNS = (("printed_line_number", "N.º"), ("product_code", "Código"), ("description", "Descripción"),
            ("quantity", "Cantidad"), ("unit", "Unidad"), ("unit_price", "Precio unit."),
            ("discount", "Descuento"), ("taxable_base", "Base"), ("line_total", "Total"))


def render_line_comparison(reference: dict, predicted: dict, errors: dict[str, dict]) -> str:
    """Render the rows paired as the evaluator pairs them, including missing and extra ones."""
    expected_rows = select_object_items(reference, "lines")
    observed_rows = select_object_items(predicted, "lines")
    if not expected_rows and not observed_rows:
        return '<p class="empty">Sin líneas.</p>'
    columns = [(name, label) for name, label in _COLUMNS
               if any(row.get(name) is not None for row in expected_rows + observed_rows)]
    has_taxes = any(select_object_items(row, "taxes") for row in expected_rows + observed_rows)
    head = "".join(f"<th>{label}</th>" for _, label in columns) + ("<th>Impuestos</th>" if has_taxes else "")
    body = []
    for expected_index, observed_index in match_line_rows(expected_rows, observed_rows):
        expected = {} if expected_index is None else expected_rows[expected_index]
        observed = {} if observed_index is None else observed_rows[observed_index]
        if expected_index is None:
            label, is_whole_wrong = "✗ de más", True
        elif observed_index is None:
            label, is_whole_wrong = f"{expected_index + 1} ✗ falta", True
        else:
            label, is_whole_wrong = str(expected_index + 1), False
        cells = []
        for name, _ in columns:
            error = None if expected_index is None else errors.get(f"/lines/{expected_index}/{name}")
            is_wrong = error is not None or (expected_index is None and observed.get(name) is not None)
            is_critical = bool(error and error["is_critical"])
            cells.append(render_comparison_cell(expected.get(name), observed.get(name), is_wrong, is_critical,
                                                "description" if name == "description" else "value"))
        if has_taxes:
            pointer = None if expected_index is None else f"/lines/{expected_index}/taxes"
            taxes = render_tax_comparison(select_object_items(expected, "taxes"),
                                          select_object_items(observed, "taxes"), errors, pointer)
            cells.append(f"<td>{taxes}</td>")
        body.append(f'<tr{" class=wrong" if is_whole_wrong else ""}><th scope="row">{label}</th>{"".join(cells)}</tr>')
    return (f'<div class="scroll"><table class="lines"><thead><tr><th>Fila</th>{head}</tr></thead>'
            f'<tbody>{"".join(body)}</tbody></table></div>')
