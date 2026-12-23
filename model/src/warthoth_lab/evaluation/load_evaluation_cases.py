"""Pairing of reference and prediction files into cases."""

from decimal import Decimal
from pathlib import Path

from ..contract.list_contract_errors import list_contract_errors
from .read_jsonl_rows import read_jsonl_rows


def load_evaluation_cases(reference_path: Path, predictions_path: Path) -> list[dict]:
    """Load one case per reference row, raising ValueError on inconsistent input."""
    references = read_jsonl_rows(reference_path)
    predictions = read_jsonl_rows(predictions_path)
    unknown_ids = sorted(set(predictions) - set(references))
    if unknown_ids:
        raise ValueError(f"predictions with unknown ids: {', '.join(unknown_ids)}")
    for case_id, row in predictions.items():
        seconds = row.get("seconds")
        is_number = isinstance(seconds, (int, Decimal)) and not isinstance(seconds, bool)
        if seconds is not None and not (is_number and seconds >= 0):
            raise ValueError(f"prediction '{case_id}': 'seconds' must be a non negative number")
    cases = []
    for case_id, row in references.items():
        errors = list_contract_errors(row.get("reference"))
        if errors:
            raise ValueError(f"reference '{case_id}' breaks the contract: {errors[0]}")
        if not isinstance(row.get("groups") or {}, dict):
            raise ValueError(f"reference '{case_id}': 'groups' must be an object")
        cases.append({"id": case_id, "reference": row["reference"], "groups": row.get("groups") or {},
                      "prediction": predictions.get(case_id)})
    return cases
