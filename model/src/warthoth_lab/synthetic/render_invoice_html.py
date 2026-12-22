"""HTML of a whole document for one layout."""

from .list_wording import list_wording
from .render_document_header import render_document_header
from .render_line_table import render_line_table
from .render_style_sheet import render_style_sheet
from .render_tax_summary import render_tax_summary
from .render_totals_block import render_totals_block

_FOOTER = ('<div class="footer keep">Documento ficticio generado para entrenamiento. Sin validez comercial '
           'ni tributaria.</div>')


def render_invoice_html(facts: dict, layout: dict) -> tuple[str, set[str]]:
    """Return the page HTML and the pointers of the values it prints."""
    printed: set[str] = set()
    wording = list_wording()[layout["wording"]]
    blocks = render_document_header(printed, layout, wording, facts)
    blocks["table"] = render_line_table(printed, layout, wording, facts["lines"])
    blocks["taxes"] = render_tax_summary(printed, layout, wording, facts["header_taxes"])
    blocks["totals"] = render_totals_block(printed, layout, wording, facts)
    blocks["footer"] = _FOOTER
    blocks["spacer"] = '<div class="spacer"></div>'

    sections = layout["sections"]
    if layout["header"] == "sidebar":
        sections = tuple(section for section in sections if section not in ("header", "parties"))
    body = "".join(
        f'<div class="row">{"".join(blocks[name] for name in section)}</div>' if isinstance(section, tuple)
        else blocks[section]
        for section in sections)
    if layout["header"] == "sidebar":
        body = (f'<div class="with-sidebar"><div class="sidebar">{blocks["header"]}{blocks["parties"]}</div>'
                f'<div class="content">{body}</div></div>')
    page = (f'<!doctype html><html lang="es"><head><meta charset="utf-8">'
            f'<style>{render_style_sheet(layout)}</style></head><body>{body}</body></html>')
    return page, printed
