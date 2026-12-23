"""Columns of a train layout, so that the model reads the page instead of learning one table by heart."""

import random

# Reading order of each optional column and how often a page prints it.
_SHARES = {"number": 0.5, "code": 0.6, "description": 1, "quantity": 0.95, "unit": 0.45, "unit_price": 0.9,
           "discount": 0.3, "base": 0.55, "tax": 0.6, "tax_amount": 0.45, "line_total": 0.6}
_MOST_COLUMNS = 9


def vary_line_columns(layout: dict, seed: str) -> dict:
    """Return the train layout with its own choice of columns; other layouts never change."""
    if layout["split"] != "train":
        return layout
    generator = random.Random(f"{seed}:columns")
    if generator.random() < 0.3:
        return layout
    columns = [name for name, share in _SHARES.items() if generator.random() < share]
    if not {"base", "line_total"} & set(columns):
        columns.append(generator.choice(("base", "line_total")))
    optional = [name for name in columns if name not in ("description", "base", "line_total")]
    while len(columns) > _MOST_COLUMNS:
        columns.remove(optional.pop(generator.randrange(len(optional))))
    if generator.random() < 0.25 and "quantity" in columns:
        columns.remove("quantity")
        columns.insert(0, "quantity")
    return {**layout, "columns": tuple(columns), "font_size": min(layout["font_size"], 10 if len(columns) > 7 else 12)}
