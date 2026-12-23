"""Fictional values of the fields that only one country prints."""

import random

from ..standard.list_country_fields import list_country_fields


def build_country_values(seed: str, country: str, document_type: str) -> dict:
    """Build the own fields of a Colombian document; those left null are not printed."""
    generator = random.Random(f"{seed}:country-values")
    is_printed = generator.random() < 0.6
    values = {}
    for field in list_country_fields(country, document_type):
        if field == "dian_resolution":
            value = f"1876{generator.randrange(10 ** 10):010d}"
            values[field] = value if generator.random() < 0.6 else None
        else:
            code = "".join(generator.choices("0123456789abcdef", k=96))
            values[field] = code if is_printed else None
    return values
