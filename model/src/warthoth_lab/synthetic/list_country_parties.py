"""Fictional companies of one country, divided so that no company crosses splits."""

import functools
import random

from .list_country_styles import list_country_styles
from .list_language_names import list_language_names

_POOL_SIZES = {"train": 150, "validation": 8, "test": 12}


def _build_tax_id(generator: random.Random, pattern: str) -> str:
    """Replace each # by a digit and each @ by a letter."""
    return "".join(str(generator.randrange(10)) if mark == "#" else generator.choice("ABCDEFGHJKLMNPRSTUVWXYZ")
                   if mark == "@" else mark for mark in pattern)


@functools.cache
def list_country_parties(country: str, split: str) -> tuple[dict, ...]:
    """List the companies of a country reserved for one split."""
    style = list_country_styles()[country]
    names = list_language_names(style["language"], split)
    parties, taken = [], set()
    for position in range(_POOL_SIZES[split]):
        generator = random.Random(f"party:{country}:{split}:{position}")
        name = None
        while name is None or name in taken:
            name = names["pattern"].format(
                kind=generator.choice(names["kinds"]), creature=generator.choice(names["creatures"]),
                trait=generator.choice(names["traits"]), suffix=generator.choice(style["suffixes"]))
        taken.add(name)
        street, house = generator.choice(names["streets"]), generator.randrange(1, 400)
        tax_id = _build_tax_id(generator, style["tax_id"])
        parties.append({
            "name": name.upper() if generator.random() < 0.25 else name,
            "number": f"{country}:{tax_id}",
            "tax_id": tax_id,
            "address": f"{house} {street}" if style["language"] in ("en", "fr") else f"{street} {house}",
            "city": generator.choice(names["cities"]),
            "phone": f"(000) {generator.randrange(200, 999)} {generator.randrange(1000, 9999)}",
            "email": f"billing{position}@{country.lower()}-{split}.example.com",
        })
    return tuple(parties)
