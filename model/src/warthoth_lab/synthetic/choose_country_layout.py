"""Layout of one document written the way a country prints its invoices."""

import random

from .list_country_styles import list_country_styles
from .list_language_wording import list_language_wording


def choose_country_layout(layout: dict, country: str, seed: str) -> dict:
    """Return the layout with the language, words, currency symbol, dates and numbers of a country."""
    generator = random.Random(f"{seed}:country-style")
    style = list_country_styles()[country]
    words = {name: generator.choice(options) for name, options in list_language_wording(style["language"]).items()}
    words.update(tax_id=generator.choice(style["tax_label"]), IVA=style["tax_name"])
    # Two equal captions on one page would leave the label ambiguous.
    if words["base"] == words["line_total"]:
        words["line_total"] += " +"
    if words["subtotal"] == words["grand_total"]:
        words["grand_total"] = words["grand_total"].upper()
    symbol = generator.choice(style["symbols"])
    is_last = style["is_symbol_last"] and generator.random() < 0.7
    return {**layout, "words": words, "language": style["language"], "decimals": style["places"],
            "number_style": generator.choice(style["number_styles"]),
            "date_style": generator.choice(style["date_styles"]),
            "symbol": "" if is_last else symbol, "symbol_after": f" {symbol}" if is_last and symbol else "",
            "has_net_payable": False}
