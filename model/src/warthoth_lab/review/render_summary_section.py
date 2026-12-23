"""Summary of every model and the breakdown by layout and image type."""

from html import escape


def _render_counts(summary: dict) -> list[str]:
    """Render the four counts of one set of invoices as "x de n"."""
    total = summary["eligible"]
    risk = summary["risk"]
    return [f"{risk['numerator']} de {risk['denominator']}", f"{summary['auto_accepted']} de {total}",
            f"{summary['needs_review']} de {total}", f"{summary['technical_failure']} de {total}"]


def render_summary_section(data: dict) -> str:
    """Render the per model cards and the two breakdown tables."""
    cards = []
    for name in data["models"]:
        risky, accepted, review, failed = _render_counts(data["reports"][name]["summary"])
        is_risky = data["reports"][name]["summary"]["risk"]["numerator"] > 0
        cards.append(
            f'<article class="card"><h3>{escape(name)}</h3>'
            f'<p class="headline{" bad" if is_risky else ""}"><strong>{"✗ " if is_risky else ""}{risky}</strong> '
            'aceptadas tienen un error crítico</p>'
            f'<dl><div><dt>Aceptadas sin revisión</dt><dd>{accepted}</dd></div>'
            f'<div><dt>Enviadas a revisión</dt><dd>{review}</dd></div>'
            f'<div><dt>Fallidas</dt><dd>{failed}</dd></div></dl></article>')
    tables = []
    for group, title, label in (("layout", "Por diseño de factura", "Diseño"),
                                ("image_type", "Por tipo de imagen", "Tipo")):
        values = sorted({value for report in data["reports"].values() for value in report["groups"][group]})
        head = "".join(f'<th colspan="4" class="start">{escape(name)}</th>' for name in data["models"])
        columns = "".join('<th class="start">Aceptadas con error crítico</th><th>Aceptadas</th>'
                          '<th>A revisión</th><th>Fallidas</th>' for _ in data["models"])
        body = []
        for value in values:
            cells = []
            for name in data["models"]:
                counts = _render_counts(data["reports"][name]["groups"][group][value])
                cells.extend(f'<td{" class=start" if position == 0 else ""}>{count}</td>'
                             for position, count in enumerate(counts))
            shown = {"clean": "limpia", "scan": "escaneo", "photo": "foto"}.get(value, value) if group == "image_type" else value
            body.append(f'<tr><th scope="row">{escape(shown)}</th>{"".join(cells)}</tr>')
        tables.append(f'<details class="group" id="group-{group}"{" open" if group == "image_type" else ""}>'
                      f'<summary>{title}</summary><div class="scroll"><table class="breakdown"><thead>'
                      f'<tr><th rowspan="2">{label}</th>{head}</tr><tr>{columns}</tr></thead>'
                      f'<tbody>{"".join(body)}</tbody></table></div></details>')
    return (f'<section id="summary"><div class="cards">{"".join(cards)}</div>'
            '<p class="help">«Aceptada sin revisión» es la que el sistema daría por buena sin que nadie la mire. '
            'Si además tiene un error crítico (número, NIT, moneda, cantidades, precios, impuestos o totales), '
            'ese error pasaría sin que nadie lo note.</p>' + "".join(tables) + "</section>")
