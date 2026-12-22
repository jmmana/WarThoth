"""Table of the fields outside the line items."""

from .render_field_mark import render_field_mark
from .render_field_value import render_field_value

_SECTIONS = (
    ("Encabezado", "header", (("number", "Número"), ("issue_date", "Fecha de emisión"),
                              ("due_date", "Vencimiento"), ("currency", "Moneda"),
                              ("purchase_order_reference", "Orden de compra"))),
    ("Emisor", "issuer", (("name", "Nombre"), ("tax_id", "NIT"))),
    ("Receptor", "receiver", (("name", "Nombre"), ("tax_id", "NIT"))),
    ("Totales", "totals", (("subtotal", "Subtotal"), ("discount_total", "Descuentos"),
                           ("charge_total", "Cargos"), ("tax_total", "Impuestos"),
                           ("withholding_total", "Retenciones"), ("grand_total", "Total a pagar"))),
)


def render_field_table(reference: dict, predicted: dict, errors: dict[str, dict]) -> str:
    """Render expected value, value read and mark of header, parties and totals."""
    parts = ['<table class="fields"><thead><tr><th>Campo</th><th>Esperado</th><th>Leído</th>'
             '<th>Resultado</th></tr></thead>']
    for title, section, names in (("Documento", None, (("family", "Tipo"),)), *_SECTIONS):
        expected_section = reference if section is None else reference.get(section) or {}
        observed_section = predicted if section is None else predicted.get(section)
        observed_section = observed_section if isinstance(observed_section, dict) else {}
        rows = []
        for name, label in names:
            pointer = f"/{name}" if section is None else f"/{section}/{name}"
            expected, observed, error = expected_section.get(name), observed_section.get(name), errors.get(pointer)
            if expected is None and observed is None and error is None:
                continue
            rows.append(f'<tr{" class=wrong" if error else ""}><th scope="row">{label}</th>'
                        f'<td>{render_field_value(expected)}</td>'
                        f'<td>{render_field_value(observed, "no leído")}</td>'
                        f'<td>{render_field_mark(error)}</td></tr>')
        if rows:
            parts.append(f'<tbody><tr class="section"><th colspan="4">{title}</th></tr>{"".join(rows)}</tbody>')
    return "".join(parts) + "</table>"
