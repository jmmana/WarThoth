"""Fixed pool of fictional companies, divided so that no company crosses splits."""

import random

from .compute_check_digit import compute_check_digit

_POOL_SIZES = {"train": 36, "validation": 10, "test": 14}
_KINDS = ("Comercializadora", "Distribuciones", "Inversiones", "Industrias", "Servicios", "Suministros",
          "Soluciones", "Agropecuaria", "Ferretería", "Papelería", "Logística", "Alimentos")
_CREATURES = ("Unicornio", "Dragón", "Grifo", "Fénix", "Quimera", "Centauro", "Kraken", "Pegaso", "Minotauro",
              "Basilisco", "Hipogrifo", "Sirena", "Cíclope", "Esfinge", "Golem")
_TRAITS = ("de Papel", "Imaginario", "de Fantasía", "Inventado", "de Cuento", "Irreal", "de Mentira",
           "Quimérico", "de Ensueño", "Ficticio", "de Nube", "Soñado")
_SUFFIXES = ("S.A.S.", "Ltda.", "S.A.", "y Cía. S. en C.", "E.U.")
_STREETS = ("Calle", "Carrera", "Avenida", "Diagonal", "Transversal")
_CITIES = ("Villa Ficticia", "Puerto Inventado", "San Ejemplo", "Ciudad Muestra", "Valle Supuesto",
           "Monte Imaginario", "Bahía de Prueba")


def _build_party(split: str, position: int) -> dict:
    """Build one fictional company from its split and position."""
    generator = random.Random(f"party:{split}:{position}")
    name = " ".join((generator.choice(_KINDS), generator.choice(_CREATURES), generator.choice(_TRAITS),
                     generator.choice(_SUFFIXES)))
    block = {"train": 0, "validation": 4, "test": 7}[split]
    number = f"99{block}{position:03d}{generator.randrange(1000):03d}"
    return {
        "name": name,
        "number": number,
        "check_digit": compute_check_digit(number),
        "address": f"{generator.choice(_STREETS)} {generator.randrange(1, 120)} # "
                   f"{generator.randrange(1, 99)}-{generator.randrange(1, 99):02d}",
        "city": generator.choice(_CITIES),
        "phone": f"(000) {generator.randrange(200, 999)} {generator.randrange(1000, 9999)}",
        "email": f"facturacion{position}@{split}.example.com",
    }


def list_parties(split: str) -> list[dict]:
    """List the fictional companies reserved for one split."""
    return [_build_party(split, position) for position in range(_POOL_SIZES[split])]
