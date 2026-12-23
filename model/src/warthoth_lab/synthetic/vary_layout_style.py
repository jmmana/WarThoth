"""Per-document look of a train layout; validation and test layouts never change."""

import random

from .list_wording import list_wording

_FONTS = ("Arial, sans-serif", "Helvetica, sans-serif", "Verdana, sans-serif", "Tahoma, sans-serif",
          "Georgia, serif", "'Times New Roman', serif", "'Trebuchet MS', sans-serif", "'Lucida Grande', sans-serif")
_WIDE_FONTS = ("Verdana, sans-serif", "'Lucida Grande', sans-serif")
_ACCENTS = ("#1f3a5f", "#0b6e4f", "#7a2e2e", "#333333", "#4b2e83", "#5a4a00", "#00546b", "#8a1c5b", "#000000",
            "#23527c", "#6b3300", "#2f4f2f")
_DATE_STYLES = ("slash", "dash", "iso", "long", "month")


def vary_layout_style(layout: dict, seed: str) -> dict:
    """Return the layout with wording, colour, formats and font chosen from the document seed."""
    if layout["split"] != "train":
        return layout
    generator = random.Random(f"{seed}:style")
    changes = {
        "wording": generator.randrange(len(list_wording())),
        "accent": generator.choice(_ACCENTS),
        "number_style": generator.choice(("latin", "us")),
        "date_style": generator.choice(_DATE_STYLES),
        "symbol": generator.choice(("$ ", "$", "")),
    }
    if layout["table"] != "ticket":
        font = generator.choice(_FONTS)
        largest = 11 if font in _WIDE_FONTS or len(layout["columns"]) > 6 else 13
        changes.update(font=font, font_size=generator.randint(10, largest))
    return {**layout, **changes}
