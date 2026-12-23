"""Fixed pool of fictional companies, divided so that no company crosses splits."""

import functools
import random

from .compute_check_digit import compute_check_digit

_POOL_SIZES = {"train": 800, "validation": 10, "test": 14}
_KINDS = ("Comercializadora", "Distribuciones", "Inversiones", "Industrias", "Servicios", "Suministros",
          "Soluciones", "Agropecuaria", "Ferretería", "Papelería", "Logística", "Alimentos")
_CREATURES = ("Unicornio", "Dragón", "Grifo", "Fénix", "Quimera", "Centauro", "Kraken", "Pegaso", "Minotauro",
              "Basilisco", "Hipogrifo", "Sirena", "Cíclope", "Esfinge", "Golem")
_TRAITS = ("de Papel", "Imaginario", "de Fantasía", "Inventado", "de Cuento", "Irreal", "de Mentira",
           "Quimérico", "de Ensueño", "Ficticio", "de Nube", "Soñado")
_SUFFIXES = ("S.A.S.", "Ltda.", "S.A.", "y Cía. S. en C.", "E.U.")
_TRAIN_KINDS = _KINDS + ("Almacén", "Depósito", "Importadora", "Droguería", "Talleres", "Grupo", "Surtidora",
                         "Representaciones", "Constructora", "Transportes", "Cacharrería", "Centro Comercial")
_TRAIN_CREATURES = _CREATURES + ("Hada", "Duende", "Ogro", "Trol", "Leviatán", "Cerbero", "Sátiro", "Ninfa",
                                 "Yeti", "Hidra", "Gárgola", "Mandrágora")
_TRAIN_TRAITS = _TRAITS + ("de Ficción", "de Utopía", "de Leyenda", "de Mito", "de Juguete", "de Ejemplo",
                           "de Novela", "de Muestra")
_PATTERNS = (
    "{kind} {creature} {trait} {suffix}",
    "{creature} {trait} {suffix}",
    "{kind} Mundo {creature} {suffix}",
    "{kind} {creature} y {other} {suffix}",
    "{kind} {creature} {trait}",
    "{creature} & {other} {kind} {suffix}",
)
_STREETS = ("Calle", "Carrera", "Avenida", "Diagonal", "Transversal")
_CITIES = ("Villa Ficticia", "Puerto Inventado", "San Ejemplo", "Ciudad Muestra", "Valle Supuesto",
           "Monte Imaginario", "Bahía de Prueba")


def _build_train_name(generator: random.Random) -> str:
    """Compose a train company name from one of several patterns."""
    creature, other = generator.sample(_TRAIN_CREATURES, 2)
    name = generator.choice(_PATTERNS).format(
        kind=generator.choice(_TRAIN_KINDS), creature=creature, other=other,
        trait=generator.choice(_TRAIN_TRAITS), suffix=generator.choice(_SUFFIXES))
    return name.upper() if generator.random() < 0.25 else name


def _build_party(split: str, position: int, taken: set[str]) -> dict:
    """Build one fictional company from its split and position."""
    generator = random.Random(f"party:{split}:{position}")
    if split == "train":
        name = _build_train_name(generator)
        while name.casefold() in taken:
            name = _build_train_name(generator)
        taken.add(name.casefold())
    else:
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


@functools.cache
def _build_pool(split: str) -> tuple[dict, ...]:
    """Build every company of a split once; train names avoid those of the other splits."""
    taken = set()
    if split == "train":
        taken = {party["name"].casefold() for other in ("validation", "test") for party in _build_pool(other)}
    return tuple(_build_party(split, position, taken) for position in range(_POOL_SIZES[split]))


def list_parties(split: str) -> list[dict]:
    """List the fictional companies reserved for one split."""
    return list(_build_pool(split))
