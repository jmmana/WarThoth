"""The whole self contained review page."""

from html import escape
from pathlib import Path

from .render_invoice_detail import render_invoice_detail
from .render_summary_section import render_summary_section

_DECISIONS = {"auto_accepted": "Aceptada sin revisión", "needs_review": "A revisión",
              "technical_failure": "Fallida"}
_IMAGE_TYPES = {"clean": "limpia", "scan": "escaneo", "photo": "foto"}
_FILTERS = (("all", "Todas"), ("errors", "Con errores"), ("risky", "Aceptadas con error crítico"),
            ("failed", "Fallidas"))


def render_review_page(data: dict, is_fictional: bool) -> str:
    """Render the page; all content is escaped here and the script only shows or hides it."""
    folder = Path(__file__).parent
    style = (folder / "page-style.css").read_text(encoding="utf-8")
    script = (folder / "page-script.js").read_text(encoding="utf-8")
    models = data["models"]
    items, details = [], []
    for number, invoice in enumerate(data["invoices"]):
        identifier = escape(invoice["id"])
        image_type = escape(_IMAGE_TYPES.get(invoice["image_type"], invoice["image_type"]))
        pages = "".join(
            f'<figure><img src="{escape(path)}" alt="Página {page} de la factura {identifier}">'
            f'<figcaption>Página {page} de {len(invoice["pages"])}</figcaption></figure>'
            for page, path in enumerate(invoice["pages"], start=1))
        badges, panels, states = [], [], []
        for position, name in enumerate(models):
            result = invoice["results"][name]
            decision = result["decision"]
            flags = []
            if result["errors"] or decision == "technical_failure":
                flags.append("errors")
            if decision == "auto_accepted" and result["has_critical_error"]:
                flags.append("risky")
            if decision == "technical_failure":
                flags.append("failed")
            count = len(result["errors"])
            verdict = _DECISIONS[decision]
            if decision != "technical_failure":
                verdict += f" · {count} error{'es' if count != 1 else ''}" if count else " · sin errores"
                if result["has_critical_error"]:
                    verdict += " (crítico)"
            symbol = "✗" if result["errors"] or decision == "technical_failure" else "✓"
            states.append(f'<span class="state" data-model="{position}" data-flags="{" ".join(flags)}">'
                          f'<b class="{"bad" if symbol == "✗" else "ok"}">{symbol}</b> {verdict}</span>')
            badges.append(f'<button type="button" class="pick" data-model="{position}">'
                          f'<strong>{escape(name)}</strong><span><b class="{"bad" if symbol == "✗" else "ok"}">'
                          f'{symbol}</b> {verdict}</span></button>')
            panels.append(f'<div class="panel" data-model="{position}">{render_invoice_detail(invoice, result)}</div>')
        items.append(f'<li><button type="button" class="item" data-invoice="{number}"><strong>{identifier}</strong>'
                     f'<small>{escape(invoice["layout"])} · {image_type}</small>{"".join(states)}</button></li>')
        details.append(f'<template data-invoice="{number}"><div class="pages">{pages}</div>'
                       f'<div class="reading"><h3>{identifier}</h3><div class="picks">{"".join(badges)}</div>'
                       f'{"".join(panels)}</div></template>')
    options = "".join(f'<option value="{position}">{escape(name)}</option>' for position, name in enumerate(models))
    filters = "".join(f'<button type="button" data-filter="{key}">{label}</button>' for key, label in _FILTERS)
    # The first model that is not the base is the one being reviewed.
    start = next((position for position, name in enumerate(models) if "base" not in name.lower()), 0)
    notice = '<p class="notice">Facturas ficticias</p>' if is_fictional else ""
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' file:; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>Revisión de lecturas</title>
<style>{style}</style>
</head>
<body data-start="{start}">
<header><h1>Revisión de lecturas</h1>{notice}<p>{len(data["invoices"])} facturas</p><a href="#review">Ir factura por factura ↓</a></header>
<main>
{render_summary_section(data)}
<section id="review">
<div class="toolbar">
<label>Modelo <select id="model">{options}</select></label>
<div class="filters" role="group" aria-label="Filtros">{filters}</div>
<span id="position" role="status"></span>
<button type="button" id="previous">← Anterior</button><button type="button" id="next">Siguiente →</button>
<span class="zoom">Zoom <button type="button" id="zoom-out" aria-label="Alejar">−</button><button type="button" id="zoom-reset">Ajustar</button><button type="button" id="zoom-in" aria-label="Acercar">+</button></span>
</div>
<div class="workspace">
<ul id="list">{"".join(items)}</ul>
<div id="detail"></div>
<p id="nothing" hidden>Ninguna factura cumple este filtro.</p>
</div>
</section>
</main>
{"".join(details)}
<script>{script}</script>
</body>
</html>
"""
