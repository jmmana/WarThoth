"""One document before rendering to pixels: split, layout, facts, HTML and label."""

import random

from .build_invoice_facts import build_invoice_facts
from .build_label import build_label
from .list_layouts import list_layouts
from .list_parties import list_parties
from .render_invoice_html import render_invoice_html
from .vary_layout_style import vary_layout_style


def build_document(seed: int, index: int) -> dict:
    """Build document number index of a seed; layouts rotate so every one appears."""
    layouts = list_layouts()
    order = list(range(len(layouts)))
    random.Random(f"{seed}:layouts:{index // len(layouts)}").shuffle(order)
    layout = layouts[order[index % len(layouts)]]
    document_seed = f"{seed}:{index}"
    layout = vary_layout_style(layout, document_seed)
    parties = list_parties(layout["split"])
    issuer, receiver = random.Random(f"{document_seed}:parties").sample(parties, 2)
    facts = build_invoice_facts(document_seed, layout, issuer, receiver)
    page, printed = render_invoice_html(facts, layout)
    return {
        "id": f"syn-{seed}-{index:06d}",
        "seed": document_seed,
        "layout": layout,
        "split": layout["split"],
        "html": page,
        "label": build_label(facts, printed),
        "groups": {"issuer": issuer["number"], "layout": layout["id"]},
    }
