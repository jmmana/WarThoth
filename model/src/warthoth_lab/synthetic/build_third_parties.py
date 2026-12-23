"""Companies printed on a page that are neither its issuer nor its receiver."""

import random

_AUTHORITIES = {
    "es": ("Dirección de Tributos de Fantasía", "Servicio de Impuestos de Ensueño", "Agencia Tributaria Imaginaria"),
    "en": ("Imaginary Revenue Office", "Storybook Tax Agency"),
    "fr": ("Direction Fictive des Impôts",), "de": ("Finanzamt Märchenland",),
    "it": ("Agenzia Immaginaria delle Entrate",), "pt": ("Autoridade Fiscal Imaginária",),
}
_PROVIDERS = {
    "es": ("Proveedor tecnológico", "Software", "Impreso por", "Fabricante del software"),
    "en": ("Software provider", "Printed by"), "fr": ("Logiciel", "Imprimé par"), "de": ("Software", "Gedruckt von"),
    "it": ("Software", "Stampato da"), "pt": ("Processado por programa certificado", "Impresso por"),
}


def build_third_parties(seed: str, language: str, parties: list[dict], taken: tuple[dict, dict]) -> dict:
    """Choose what a page prints above and below: the tax authority, the software provider, both or nothing."""
    generator = random.Random(f"{seed}:third-parties")
    names = {party["name"] for party in taken}
    others = generator.sample([party for party in parties if party["name"] not in names], 2)
    return {
        "top": (generator.choice(_AUTHORITIES[language]), others[0]) if generator.random() < 0.35 else None,
        "bottom": (f"{generator.choice(_PROVIDERS[language])}: {others[1]['name']}", others[1])
        if generator.random() < 0.4 else None,
    }
