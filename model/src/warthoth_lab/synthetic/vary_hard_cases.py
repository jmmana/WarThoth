"""Habits of real invoices that v0.2 read badly: coded units, long tables and pages without products."""

import random


def vary_hard_cases(layout: dict, seed: str) -> dict:
    """Return the layout with coded units, more lines or trailing notes; test layouts never change."""
    if layout["split"] == "test":
        return layout
    generator = random.Random(f"{seed}:hard-cases")
    changes = {}
    if layout["table"] not in ("ticket", "cards"):
        if generator.random() < 0.6:
            columns = [column for column in layout["columns"] if column != "unit"]
            if "quantity" not in columns:
                columns.insert(columns.index("description") + 1, "quantity")
            # The free invoice of the Colombian tax office prints the unit code right before the quantity.
            position = columns.index("quantity") + (generator.random() < 0.25)
            columns.insert(position, "unit")
            changes |= {"columns": tuple(columns), "has_unit_codes": True,
                        "font_size": min(layout["font_size"], 10 if len(columns) > 7 else 12)}
        if generator.random() < 0.4:
            changes |= {"line_count": generator.randint(18, 60), "line_limit": 60}
        if generator.random() < 0.45:
            changes["note_count"] = generator.randint(2, 14)
    return {**layout, **changes}
