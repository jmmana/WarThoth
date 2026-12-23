"""Unit codes that electronic invoices print instead of a word."""

import random

# UN/ECE recommendation 20 and the codes that some countries print; 94 is by far the most common in Colombia.
_CODES = {"KG": ("KGM", "28"), "MT": ("MTR",), "GL": ("GLL",), "HORA": ("HUR",), "HR": ("HUR",), "H": ("HUR",),
          "Std": ("HUR",), "ORE": ("HUR",), "LT": ("LTR",), "CAJA": ("BX", "CS"), "BOX": ("BX",)}
_PIECE_CODES = ("94", "94", "94", "94", "EA", "NIU", "H87", "C62", "ZZ", "E48", "70", "999", "07", "6", "1")


def choose_unit_code(unit: str, seed: str) -> str:
    """Return the code printed for a unit; every line of a document uses the same one for the same unit."""
    generator = random.Random(f"{seed}:unit-code:{unit}")
    if unit in _CODES and generator.random() < 0.6:
        return generator.choice(_CODES[unit])
    return random.Random(f"{seed}:unit-code").choice(_PIECE_CODES)
