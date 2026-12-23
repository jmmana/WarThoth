"""Conversion of the internal document to the standard invoice."""

from .field_names import HEADER, LINE, PARTY, TAX, TAX_KINDS, TOTALS
from .list_country_fields import list_country_fields

# Elsewhere the same tax has another name (VAT, TVA, IGV), so its name is left unknown.
_IVA_COUNTRIES = ("AR", "BO", "CL", "CO", "CR", "EC", "ES", "GT", "IT", "MX", "NI", "PT", "PY", "SV", "UY", "VE")


def _build_taxes(taxes: list[dict], country: str | None) -> list[dict]:
    """Name every tax by its general type and its local name."""
    built = []
    for tax in taxes:
        kind, name = TAX_KINDS[tax["code"]]
        if tax["code"] == "IVA" and country not in _IVA_COUNTRIES:
            name = None
        built.append({"type": "withholding" if tax["is_withholding"] else kind, "name": name,
                      **{field: tax[field] for field in TAX}})
    return built


def build_standard_invoice(document: dict, country: str | None = None,
                           country_values: dict | None = None) -> dict:
    """Build the standard invoice from a valid internal document; what was not read stays null."""
    country_values = country_values or {}
    return {
        "schema_version": "1.0",
        "country": country,
        "document_type": document["family"],
        **{field: document["header"][field] for field in HEADER},
        "issuer": {field: document["issuer"][field] for field in PARTY},
        "receiver": {field: document["receiver"][field] for field in PARTY},
        "lines": [{**{name: line[field] for field, name in LINE.items()},
                   "taxes": _build_taxes(line["taxes"], country)} for line in document["lines"]],
        "taxes": _build_taxes(document["header_taxes"], country),
        "totals": {name: document["totals"][field] for field, name in TOTALS.items()},
        "country_fields": {field: country_values.get(field)
                           for field in list_country_fields(country, document["family"])},
    }
