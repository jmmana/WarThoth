"""Full evaluation report with optional group breakdown."""

from decimal import Decimal

from .build_case_result import build_case_result
from .build_summary_report import build_summary_report


def build_evaluation_report(cases: list[dict], tolerance: Decimal = Decimal(0)) -> dict:
    """Build the report for cases of the form {id, reference, groups, prediction}."""
    results = [build_case_result(case, tolerance) for case in cases]
    members: dict[str, dict[str, list]] = {}
    for result in results:
        for name, value in result["groups"].items():
            members.setdefault(name, {}).setdefault(str(value), []).append(result)
    return {
        "tolerance": str(tolerance),
        "summary": build_summary_report(results),
        "groups": {name: {value: build_summary_report(subset) for value, subset in sorted(values.items())}
                   for name, values in sorted(members.items())},
        "documents": [{key: value for key, value in result.items() if key != "outcomes"} for result in results],
    }
