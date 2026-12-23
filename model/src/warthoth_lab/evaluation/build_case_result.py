"""Decision and comparison of a single evaluation case."""

import json
from decimal import Decimal

from ..contract.list_contract_errors import list_contract_errors
from .check_invoice_arithmetic import check_invoice_arithmetic
from .compare_invoice_documents import compare_invoice_documents
from .list_missing_essentials import list_missing_essentials


def build_case_result(case: dict, tolerance: Decimal = Decimal(0)) -> dict:
    """Build the result of one case; the tolerance is for arithmetic only, never for reading errors."""
    prediction = case.get("prediction")
    output, failure = None, None
    if prediction is None:
        failure = "missing prediction"
    elif prediction.get("error"):
        failure = f"reported error: {prediction['error']}"
    elif prediction.get("output") is None:
        failure = "missing output"
    else:
        output = prediction["output"]
        if isinstance(output, str):
            try:
                output = json.loads(output, parse_float=Decimal)
            except (ValueError, RecursionError):
                failure = "invalid JSON"

    contract_errors, checks, missing_essentials = [], [], []
    predicted = output if failure is None and isinstance(output, dict) else {}
    if failure is None:
        contract_errors = list_contract_errors(output)
        checks = check_invoice_arithmetic(predicted, tolerance)
        missing_essentials = list_missing_essentials(predicted)
    comparison = compare_invoice_documents(case["reference"], predicted)
    if failure is not None:
        comparison["outcomes"] = [pair for pair in comparison["outcomes"] if not pair[1].startswith("unreadable")]

    needs_review = bool(contract_errors) or bool(missing_essentials) or any(
        check["status"] == "failed"
        or (check["name"] == "/totals/grand_total" and check["status"] == "insufficient_data")
        for check in checks)
    if failure is not None:
        decision = "technical_failure"
    else:
        decision = "needs_review" if needs_review else "auto_accepted"
    return {
        "id": case["id"],
        "groups": case.get("groups") or {},
        "decision": decision,
        "failure": failure,
        "has_critical_error": any(error["is_critical"] for error in comparison["errors"]),
        "contract_errors": contract_errors,
        "missing_essentials": missing_essentials,
        "checks": checks,
        "seconds": None if prediction is None else prediction.get("seconds"),
        **comparison,
    }
