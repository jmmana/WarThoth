"""Validation of a document written by a person, with the Engine rules."""

from decimal import Decimal

from warthoth_engine.build_review_reasons import build_review_reasons
from warthoth_engine.is_tax_authority import is_tax_authority
from warthoth_lab.evaluation.build_case_result import build_case_result


def check_revision_document(document: dict, tolerance: Decimal) -> tuple[dict, list[dict]]:
    """Return the checks and review reasons of a document, without any reference."""
    # The same call as the Engine: an empty reference leaves only the reference-free rules.
    case = build_case_result({"id": "input", "reference": {}, "prediction": {"output": document}}, tolerance)
    checks = {"contract_errors": case["contract_errors"], "missing_essentials": case["missing_essentials"],
              "arithmetic": case["checks"]}
    reasons = build_review_reasons(checks, [], False, case["decision"] != "auto_accepted")
    # Correcting another field must not hide that the tax office is still the issuer.
    if is_tax_authority(document.get("issuer") or {}):
        reasons.append({"code": "issuer_is_tax_authority", "path": "/issuer/tax_id"})
    return checks, reasons
