"""Projection of an existing result into a named, versioned profile."""

from .build_accounting_view import build_accounting_view
from .build_canonical_view import build_canonical_view
from .build_codian_view import build_codian_view
from .list_unfilled_fields import list_unfilled_fields

PROFILES = {"canonical": ("0.1", build_canonical_view), "accounting": ("0.1", build_accounting_view),
            "co-dian": ("0.1", build_codian_view)}
_PROVENANCE = ("input_sha256", "source", "model_id", "model_revision", "engine_version", "schema_version",
               "pdf_name")


def project_profile(result: dict, name: str) -> dict:
    """Build a view of a result without reading the document again; a missing value stays null."""
    version, build_view = PROFILES[name]
    data, unfilled = None, {}
    if result["document"] is not None:
        data, sources = build_view(result)
        unfilled = list_unfilled_fields(data, sources, result["document"].get("field_states", {}))
    return {"profile": {"name": name, "version": version},
            "notice": "Not a DIAN certification or tax validation." if name == "co-dian" else None,
            "decision": result["decision"], "reasons": result["reasons"], "failure": result["failure"],
            "data": data, "unfilled": unfilled,
            "provenance": {key: result["metadata"].get(key) for key in _PROVENANCE}}
