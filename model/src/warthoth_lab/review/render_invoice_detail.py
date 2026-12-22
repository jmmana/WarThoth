"""Detail of one invoice as read by one model."""

import json
from html import escape

from ..evaluation.select_object_items import select_object_items
from .build_parsed_output import build_parsed_output
from .render_field_table import render_field_table
from .render_line_comparison import render_line_comparison
from .render_review_reasons import render_review_reasons
from .render_tax_comparison import render_tax_comparison


def render_invoice_detail(invoice: dict, result: dict) -> str:
    """Render fields, taxes, lines, warnings and the raw answer."""
    reference = invoice["reference"]
    predicted = build_parsed_output(result)
    errors = {error["pointer"]: error for error in result["errors"] if error.get("pointer")}
    prediction = result["prediction"]
    if prediction is None:
        raw = "(sin respuesta)"
    else:
        raw = prediction.get("output")
        if not isinstance(raw, str):
            raw = json.dumps(prediction if raw is None else raw, ensure_ascii=False, indent=2, default=str)
    header_taxes = render_tax_comparison(select_object_items(reference, "header_taxes"),
                                         select_object_items(predicted, "header_taxes"), errors, "/header_taxes")
    return (render_review_reasons(result)
            + render_field_table(reference, predicted, errors)
            + f'<h4>Impuestos del documento</h4><div class="scroll">{header_taxes}</div>'
            + "<h4>Líneas</h4>" + render_line_comparison(reference, predicted, errors)
            + f'<details><summary>Respuesta original del modelo</summary><pre>{escape(raw)}</pre></details>')
