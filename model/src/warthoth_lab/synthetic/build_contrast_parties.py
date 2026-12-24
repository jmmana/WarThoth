"""The tax authority and the software maker that a page prints although they are not its parties."""

import random

from .compute_check_digit import compute_check_digit
from .list_authority_names import list_authority_names
from .list_country_styles import list_country_styles

_MAKER_HEADS = ("Sistemas", "Software", "Soluciones Digitales", "Tecnologías", "Factura Fácil", "Nube Contable")
_MAKER_TAILS = {"train": ("Quimera", "Pegaso", "Fénix", "Grifo", "Duende", "Hidra", "Kraken", "Golem"),
                "validation": ("Basilisco", "Esfinge")}
_MAKER_SUFFIXES = ("S.A.S.", "Ltda.", "S.A.", "Inc.", "S.L.", "GmbH")


def _build_identity(generator: random.Random, name: str, country: str, split: str) -> dict:
    """Give a name a fictional tax id shaped like those of the country."""
    if country == "CO":
        number = f"99{ {'train': 0, 'validation': 4}[split]}{generator.randrange(900, 1000)}{generator.randrange(1000):03d}"
        return {"name": name, "number": number, "check_digit": compute_check_digit(number)}
    pattern = list_country_styles()[country]["tax_id"]
    letters = "ABCDEFGHJKLMNPRSTUVWXYZ"
    return {"name": name, "tax_id": "".join(
        str(generator.randrange(10)) if mark == "#" else generator.choice(letters) if mark == "@" else mark
        for mark in pattern)}


def _abbreviate(name: str) -> str:
    """Join the initials of the capitalised words of a name, as a logo would."""
    return "".join(word[0] for word in name.title().split() if len(word) > 3).upper()


def _choose_places(generator: random.Random, form: str) -> list[str]:
    """Choose where the authority is printed; a bare or short mention sits mostly on the last page."""
    shares = {"bare": {"last_page": 0.75, "totals": 0.25, "footer": 0.1},
              "acronym": {"last_page": 0.7, "totals": 0.25, "footer": 0.15, "header": 0.1},
              "full": {"header": 0.4, "footer": 0.3, "last_page": 0.35, "totals": 0.3}}[form]
    places = [place for place, share in shares.items() if generator.random() < share]
    return places or ["last_page"]


def build_contrast_parties(seed: str, language: str, split: str, country: str) -> dict:
    """Choose the authority and the software maker of a page and the places where each is printed."""
    generator = random.Random(f"{seed}:contrast-parties")
    authority, places, form, acronym = None, [], None, None
    if generator.random() < 0.85:
        name = generator.choice(list_authority_names(language, split))
        authority = _build_identity(generator, name.upper() if generator.random() < 0.3 else name, country, split)
        form = generator.choices(("bare", "acronym", "full"), weights=(55, 30, 15))[0]
        places = _choose_places(generator, form)
        # A bare id usually has the short name printed somewhere else, as a logo without any number.
        if form != "full" and generator.random() < (0.6 if form == "bare" else 0.2):
            places.append("logo")
        acronym = _abbreviate(name)
    maker = None
    if generator.random() < 0.6:
        name = (f"{generator.choice(_MAKER_HEADS)} {generator.choice(_MAKER_TAILS[split])} "
                f"{generator.choice(_MAKER_SUFFIXES)}")
        maker = _build_identity(generator, name, country, split)
    return {"seed": seed, "authority": authority, "form": form, "acronym": acronym, "places": places,
            "maker": maker}
