"""Reasons why a document cannot be accepted without a person."""


def build_review_reasons(checks: dict, lost_values: list[str], is_cut: bool, is_rejected: bool) -> list[dict]:
    """Build the review reasons; an empty list means the document can be accepted."""
    reasons = [{"code": "answer_cut"}] if is_cut else []
    reasons += [{"code": "contract_error", "detail": error} for error in checks["contract_errors"]]
    # Some countries print no issuer id, so a person may still approve that invoice.
    reasons += [{"code": "missing_issuer_id" if path == "/issuer/tax_id" else "missing_essential", "path": path}
                for path in checks["missing_essentials"]]
    reasons += [{"code": "value_not_normalized", "path": path} for path in lost_values]
    for check in checks["arithmetic"]:
        if check["status"] == "failed":
            reasons.append({"code": "arithmetic_mismatch", "path": check["name"],
                            "expected": check["expected"], "observed": check["observed"]})
        elif check["status"] == "insufficient_data" and check["name"] == "/totals/grand_total":
            reasons.append({"code": "total_not_verifiable", "path": check["name"]})
    # The lab decision rule stays authoritative even if it grows a condition not explained above.
    if is_rejected and not reasons:
        reasons.append({"code": "rejected_by_checks"})
    return reasons
