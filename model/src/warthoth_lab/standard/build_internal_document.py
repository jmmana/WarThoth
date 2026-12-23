"""Conversion of a standard invoice back to the internal document."""

from .field_names import HEADER, LINE, PARTY, TAX, TAX_KINDS, TOTALS

_CODE_BY_NAME = {name: code for code, (_, name) in TAX_KINDS.items() if name}
_CODE_BY_TYPE = {"vat": "IVA", "consumption": "INC"}


def find_tax_code(kind: object, name: object) -> str:
    """Find the internal code of a tax by its local name or else by its type."""
    return (_CODE_BY_NAME.get(name) if isinstance(name, str) else None) or (
        _CODE_BY_TYPE.get(kind, "OTHER") if isinstance(kind, str) else "OTHER")


def _build_taxes(taxes: list[dict]) -> list[dict]:
    """Return the internal code of every tax."""
    return [{"code": find_tax_code(tax["type"], tax["name"]),
             **{field: tax[field] for field in TAX}, "is_withholding": tax["type"] == "withholding"}
            for tax in taxes]


def build_internal_document(invoice: dict) -> dict:
    """Build the internal document from a valid standard invoice, so both are checked by the same rules."""
    return {
        "schema_version": "0.1",
        "family": invoice["document_type"],
        "header": {field: invoice[field] for field in HEADER},
        "issuer": {field: invoice["issuer"][field] for field in PARTY},
        "receiver": {field: invoice["receiver"][field] for field in PARTY},
        "lines": [{**{field: line[name] for field, name in LINE.items()}, "taxes": _build_taxes(line["taxes"])}
                  for line in invoice["lines"]],
        "header_taxes": _build_taxes(invoice["taxes"]),
        "totals": {field: invoice["totals"][name] for field, name in TOTALS.items()},
        "field_states": {},
    }
