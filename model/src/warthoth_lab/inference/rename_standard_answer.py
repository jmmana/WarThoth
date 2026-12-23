"""Internal field names for a raw answer written in the standard invoice format."""

from ..standard.build_internal_document import find_tax_code
from ..standard.field_names import HEADER, LINE, TOTALS


def _list_objects(value: object) -> list[dict]:
    """Keep the objects of a list, or nothing when it is not a list."""
    return [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []


def _rename_taxes(value: object) -> list[dict]:
    """Give every tax its internal code."""
    return [{**tax, "code": find_tax_code(tax.get("type"), tax.get("name")),
             "is_withholding": tax.get("type") == "withholding"} for tax in _list_objects(value)]


def rename_standard_answer(answer: dict) -> dict:
    """Rename the fields of a standard answer, which may be incomplete, without changing any value."""
    totals = answer.get("totals") if isinstance(answer.get("totals"), dict) else {}
    return {
        "family": answer.get("document_type"),
        "header": {field: answer.get(field) for field in HEADER},
        "issuer": answer.get("issuer"),
        "receiver": answer.get("receiver"),
        "lines": [{**{field: line.get(name) for field, name in LINE.items()},
                   "taxes": _rename_taxes(line.get("taxes"))} for line in _list_objects(answer.get("lines"))],
        "header_taxes": _rename_taxes(answer.get("taxes")),
        "totals": {field: totals.get(name) for field, name in TOTALS.items()},
    }
