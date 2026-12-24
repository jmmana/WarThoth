"""Issuer and receiver side by side or in each other's place."""

import random


def vary_party_placement(layout: dict, seed: str) -> dict:
    """Return the layout with its parties paired or swapped in some documents; own designs keep theirs."""
    generator = random.Random(f"{seed}:placement")
    if layout.get("keeps_design") or layout["header"] == "sidebar" or layout["table"] == "ticket":
        return layout
    if generator.random() >= 0.4:
        return layout
    css = layout.get("css", "") + ".paired{display:flex;gap:20px} .paired>div{flex:1}"
    return {**layout, "parties": generator.choice(("paired", "receiver_first")), "css": css}
