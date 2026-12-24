"""HTML of a whole document for one layout."""

from .list_wording import list_wording
from .render_contrast_body import render_contrast_body
from .render_country_values import render_country_values
from .render_document_header import render_document_header
from .render_line_table import render_line_table
from .render_style_sheet import render_style_sheet
from .render_tax_summary import render_tax_summary
from .render_third_party import render_third_party
from .render_totals_block import render_totals_block

_FOOTER = "Documento ficticio generado para entrenamiento. Sin validez comercial ni tributaria."


def _render_body(blocks: dict, layout: dict, outside: dict, facts: dict) -> str:
    """Assemble the sections of a layout between the third parties and the notes."""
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
    return outside.get("top", "") + body + outside.get("bottom", "") + facts.get("notes", "")


def render_invoice_html(facts: dict, layout: dict) -> tuple[str, set[str]]:
    """Return the page HTML and the pointers of the values it prints."""
    printed: set[str] = set()
    wording = layout.get("words") or list_wording()[layout["wording"]]
    blocks = render_document_header(printed, layout, wording, facts)
    blocks["table"] = render_line_table(printed, layout, wording, facts["lines"])
    blocks["taxes"] = render_tax_summary(printed, layout, wording, facts["header_taxes"])
    blocks["totals"] = render_totals_block(printed, layout, wording, facts)
    footer = f'<div class="footer keep">{wording.get("footer", _FOOTER)}</div>'
    blocks["footer"] = render_country_values(printed, facts.get("country_values") or {}) + footer
    outside = {place: render_third_party(party, wording, facts["has_dotted_tax_id"])
               for place, party in facts.get("third_parties", {}).items()}
    blocks["spacer"] = '<div class="spacer"></div>'

    if facts.get("contrast"):
        body = render_contrast_body(blocks, layout, wording, facts)
    else:
        body = _render_body(blocks, layout, outside, facts)
    page = (f'<!doctype html><html lang="{layout.get("language", "es")}"><head><meta charset="utf-8">'
            f'<style>{render_style_sheet(layout)}{layout.get("css", "")}</style></head><body>{body}</body></html>')
    return page, printed
