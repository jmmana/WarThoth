"""One document before rendering to pixels: split, layout, facts, HTML and label."""

import random

from .build_country_values import build_country_values
from .build_invoice_facts import build_invoice_facts
from .build_label import build_label
from .build_third_parties import build_third_parties
from .choose_country_layout import choose_country_layout
from .choose_unit_code import choose_unit_code
from .list_country_parties import list_country_parties
from .list_country_styles import list_country_styles
from .list_layouts import list_layouts
from .list_parties import list_parties
from .render_invoice_html import render_invoice_html
from .render_trailing_notes import render_trailing_notes
from .vary_hard_cases import vary_hard_cases
from .vary_layout_style import vary_layout_style
from .vary_line_columns import vary_line_columns


def _choose_country(seed: str) -> str:
    """Choose Colombia for two documents of every five and any other country for the rest."""
    generator = random.Random(f"{seed}:country")
    return "CO" if generator.random() < 0.4 else generator.choice(tuple(list_country_styles()))


def build_document(seed: int, index: int, has_countries: bool = False, has_hard_cases: bool = False) -> dict:
    """Build document number index of a seed; layouts rotate so every one appears; Colombian unless told."""
    layouts = list_layouts()
    order = list(range(len(layouts)))
    random.Random(f"{seed}:layouts:{index // len(layouts)}").shuffle(order)
    layout = layouts[order[index % len(layouts)]]
    document_seed = f"{seed}:{index}"
    layout = vary_layout_style(layout, document_seed)
    if has_countries:
        layout = vary_line_columns(layout, document_seed)
    if has_hard_cases:
        layout = vary_hard_cases(layout, document_seed)
    country = _choose_country(document_seed) if has_countries else "CO"
    style = list_country_styles().get(country)
    if style:
        layout = choose_country_layout(layout, country, document_seed)
    parties = list_country_parties(country, layout["split"]) if style else list_parties(layout["split"])
    issuer, receiver = random.Random(f"{document_seed}:parties").sample(parties, 2)
    facts = build_invoice_facts(document_seed, layout, issuer, receiver, style)
    if layout.get("has_unit_codes"):
        for line in facts["lines"]:
            line["unit"] = choose_unit_code(line["unit"], document_seed)
    if layout.get("note_count"):
        facts["notes"] = render_trailing_notes(layout["note_count"], layout.get("language", "es"), document_seed)
    own = {}
    if has_countries:
        facts["country_values"] = build_country_values(document_seed, country, facts["family"])
        facts["third_parties"] = build_third_parties(
            document_seed, layout.get("language", "es"), parties, (issuer, receiver))
        own = {"country": country, "country_values": facts["country_values"],
               "tax_name": style["tax_name"] if style else None}
    page, printed = render_invoice_html(facts, layout)
    return {
        "id": f"syn-{seed}-{index:06d}",
        "seed": document_seed,
        "layout": layout,
        "split": layout["split"],
        "html": page,
        "label": build_label(facts, printed),
        "groups": {"issuer": issuer["number"], "layout": layout["id"]},
        **own,
    }
