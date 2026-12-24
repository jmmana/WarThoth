"""Body of a page that prints companies which are not its parties and may end on a separate page."""

import random

from .render_blank_withholdings import render_blank_withholdings
from .render_contrast_parties import render_contrast_parties

_BREAK = '<div class="new-page"></div>'
_INTROS = {
    "es": "Apreciados señores: a continuación relacionamos los valores correspondientes a su pedido.",
    "en": "Dear customer, please find below the amounts for your order.",
    "fr": "Madame, Monsieur, veuillez trouver ci-dessous le détail de votre commande.",
    "de": "Sehr geehrte Damen und Herren, nachstehend berechnen wir Ihnen wie folgt.",
    "it": "Gentile cliente, di seguito gli importi relativi al Suo ordine.",
    "pt": "Exmos. Senhores, segue a discriminação dos valores da vossa encomenda.",
}


def _render_section(blocks: dict, section) -> str:
    """Render one block, a row of blocks or a column inside a row."""
    if isinstance(section, tuple):
        return f'<div class="row">{"".join(_render_section(blocks, name) for name in section)}</div>'
    if isinstance(section, list):
        return f'<div class="column">{"".join(_render_section(blocks, name) for name in section)}</div>'
    return blocks[section]


def _holds_totals(section) -> bool:
    """Tell whether a section prints the totals."""
    if isinstance(section, (tuple, list)):
        return any(_holds_totals(name) for name in section)
    return section == "totals"


def render_contrast_body(blocks: dict, layout: dict, wording: dict, facts: dict) -> str:
    """Assemble the sections of a layout around the authority, the software maker and blank rows."""
    contrast = facts["contrast"]
    language = layout.get("language", "es")
    outside = render_contrast_parties(contrast["parties"], wording, language, facts["has_dotted_tax_id"])
    generator = random.Random(f"{contrast['parties']['seed']}:contrast-body")
    blank = render_blank_withholdings(contrast["withholdings"], wording)
    # One column, so that the blank rows stay under the taxes when those share a row.
    taxes = f'<div class="column">{blocks["taxes"]}{blank}</div>' if blank else blocks["taxes"]
    blocks = {**blocks, "intro": f'<div class="keep" style="margin-bottom:14px">{_INTROS[language]}</div>',
              "new_page": _BREAK,
              "taxes": taxes}
    sections = list(layout["sections"])
    if layout["header"] == "sidebar":
        sections = [section for section in sections if section not in ("header", "parties")]
    parts = [_render_section(blocks, section) for section in sections]
    position = next(index for index, section in enumerate(sections) if _holds_totals(section))
    # What travels to the last page with the authority: the totals, the unique code or nothing.
    company = None
    if "last_page" in outside and "new_page" not in sections:
        company = generator.choice(("totals", "code", "alone"))
    moves_totals = company == "totals" and position > 0
    if "totals" in outside:
        if sections[position] == "totals":
            parts[position] = (f'<div class="row"><div style="flex:1">{outside["totals"]}</div>'
                               f'{blocks["totals"]}</div>')
        else:
            parts[position] += outside["totals"]
    if moves_totals:
        parts[position] = _BREAK + parts[position]
    if company == "code" and "footer" in sections:
        index = sections.index("footer")
        parts[index] = _BREAK + outside["last_page"] + parts[index]
    body = "".join(parts)
    if "last_page" in outside and not (company == "code" and "footer" in sections):
        body += ("" if moves_totals or "new_page" in sections else _BREAK) + outside["last_page"]
    if layout["header"] == "sidebar":
        body = (f'<div class="with-sidebar"><div class="sidebar">{blocks["header"]}{blocks["parties"]}</div>'
                f'<div class="content">{body}</div></div>')
    top = outside.get("logo", "") + outside.get("header", "") + outside.get("maker_top", "")
    bottom = outside.get("footer", "") + outside.get("maker_bottom", "")
    return top + body + bottom + facts.get("notes", "")
