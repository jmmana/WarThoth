"""Aggregated metrics over a set of case results."""

from collections import Counter

from .build_rate import build_rate
from .compute_latency_summary import compute_latency_summary


def _build_scores(true_count: int, false_positive_count: int, false_negative_count: int) -> dict:
    """Build precision, recall and F1 from the three counts."""
    return {
        "true_positives": true_count,
        "false_positives": false_positive_count,
        "false_negatives": false_negative_count,
        "precision": build_rate(true_count, true_count + false_positive_count),
        "recall": build_rate(true_count, true_count + false_negative_count),
        "f1": build_rate(2 * true_count, 2 * true_count + false_positive_count + false_negative_count),
    }


def _build_field_scores(kinds: Counter) -> dict:
    """Build the metrics of one field from its outcome counts."""
    true_count = kinds["exact"] + kinds["normalized"]
    scores = _build_scores(true_count, kinds["wrong"] + kinds["unsupported"], kinds["wrong"] + kinds["missing"])
    return {
        **scores,
        "exact_matches": kinds["exact"],
        "normalized_only_matches": kinds["normalized"],
        "unsupported_values": kinds["unsupported"],
        "unreadable_abstentions": kinds["unreadable_abstention"],
        "unreadable_unsupported_values": kinds["unreadable_unsupported"],
    }


def build_summary_report(results: list[dict]) -> dict:
    """Build decisions, coverage, risk, field, row and latency metrics."""
    decisions = Counter(result["decision"] for result in results)
    eligible_count = len(results)
    accepted_count = decisions["auto_accepted"]
    review_count = decisions["needs_review"]
    failure_count = decisions["technical_failure"]
    assert eligible_count == accepted_count + review_count + failure_count, "decisions do not add up"

    risky_count = sum(r["has_critical_error"] for r in results if r["decision"] == "auto_accepted")
    caught_count = sum(r["has_critical_error"] for r in results if r["decision"] == "needs_review")
    answered = [result for result in results if result["decision"] != "technical_failure"]
    compliant_count = sum(not result["contract_errors"] for result in answered)

    fields: dict[str, Counter] = {}
    for result in results:
        for field, kind in result["outcomes"]:
            fields.setdefault(field, Counter())[kind] += 1
    complete_count = sum(result["rows"]["complete"] for result in results)
    reference_count = sum(result["rows"]["reference"] for result in results)
    predicted_count = sum(result["rows"]["predicted"] for result in results)

    return {
        "eligible": eligible_count,
        "auto_accepted": accepted_count,
        "needs_review": review_count,
        "technical_failure": failure_count,
        "coverage": build_rate(accepted_count, eligible_count),
        "risk": build_rate(risky_count, accepted_count),
        "review_precision": build_rate(caught_count, review_count),
        "review_recall": build_rate(caught_count, caught_count + risky_count),
        "valid_json": build_rate(len(answered), eligible_count),
        "schema_compliance": build_rate(compliant_count, eligible_count),
        "rows": _build_scores(complete_count, predicted_count - complete_count, reference_count - complete_count),
        "fields": {field: _build_field_scores(kinds) for field, kinds in sorted(fields.items())},
        "latency": compute_latency_summary([r["seconds"] for r in results if r["seconds"] is not None]),
    }
