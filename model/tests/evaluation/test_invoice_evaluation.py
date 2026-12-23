"""Behaviour of the invoice extraction evaluator."""

import copy
import json
from decimal import Decimal
from pathlib import Path

import pytest

from warthoth_lab.evaluation.build_evaluation_report import build_evaluation_report
from warthoth_lab.evaluation.check_invoice_arithmetic import check_invoice_arithmetic
from warthoth_lab.evaluation.compare_tax_identifiers import compare_tax_identifiers
from warthoth_lab.evaluation.compute_latency_summary import compute_latency_summary
from warthoth_lab.evaluation.run_evaluation_command import run_evaluation_command

EXAMPLES = Path(__file__).parents[3] / "schemas" / "invoice-extraction" / "examples"


def _load_example(name: str) -> dict:
    """Load one contract example."""
    return json.loads((EXAMPLES / name).read_text(encoding="utf-8"))


F1 = _load_example("f1-two-rates.json")
F2 = _load_example("f2-swapped-line-taxes.json")


def _build_case(output: object, reference: dict = F1, case_id: str = "a", **prediction: object) -> dict:
    """Build one case with a prediction."""
    return {"id": case_id, "reference": reference, "prediction": {"id": case_id, "output": output, **prediction}}


def _build_report(output: object, reference: dict = F1) -> tuple[dict, dict]:
    """Evaluate one output and return its summary and document result."""
    report = build_evaluation_report([_build_case(output, reference)])
    return report["summary"], report["documents"][0]


def test_accepts_identical_prediction() -> None:
    """F1 against F1 is accepted without errors."""
    summary, document = _build_report(json.dumps(F1))
    assert document["decision"] == "auto_accepted"
    assert document["errors"] == [] and document["contract_errors"] == []
    assert {check["status"] for check in document["checks"]} == {"passed"}
    assert summary["coverage"] == {"numerator": 1, "denominator": 1, "value": 1.0}
    assert summary["risk"]["numerator"] == 0
    assert summary["rows"]["f1"]["value"] == 1.0
    assert summary["fields"]["totals.grand_total"]["exact_matches"] == 1


def test_sends_swapped_line_taxes_to_review() -> None:
    """F2 balances its total but still needs review."""
    summary, document = _build_report(F2)
    statuses = {check["name"]: check["status"] for check in document["checks"]}
    assert document["decision"] == "needs_review"
    assert statuses["/totals/grand_total"] == statuses["/totals/tax_total"] == "passed"
    assert statuses["/lines/0/taxes/0/amount"] == statuses["/lines/1/taxes/0/amount"] == "failed"
    assert document["has_critical_error"]
    assert summary["fields"]["lines.taxes.amount"]["false_positives"] == 2
    assert summary["rows"]["true_positives"] == 0
    assert summary["review_recall"]["value"] == 1.0


def test_counts_accepted_wrong_document_as_risk() -> None:
    """A consistent but wrong document is accepted and counted as risk."""
    output = copy.deepcopy(F1)
    output["header"]["number"] = "F-00071"
    summary, document = _build_report(output)
    assert document["decision"] == "auto_accepted"
    assert summary["risk"] == {"numerator": 1, "denominator": 1, "value": 1.0}


def test_reports_null_rates_for_zero_denominators() -> None:
    """Empty and failed sets never divide by zero."""
    empty = build_evaluation_report([])["summary"]
    assert empty["coverage"] == {"numerator": 0, "denominator": 0, "value": None}
    assert empty["latency"]["p95_seconds"] is None
    failed, _ = _build_report("{not json")
    assert failed["technical_failure"] == 1
    assert failed["risk"]["value"] is None
    assert failed["fields"]["header.number"]["false_negatives"] == 1


@pytest.mark.parametrize("prediction", [None, {"id": "a", "error": "timeout"}, {"id": "a", "output": "```"}])
def test_marks_technical_failures(prediction: dict | None) -> None:
    """Missing, errored and unparseable predictions are technical failures."""
    report = build_evaluation_report([{"id": "a", "reference": F1, "prediction": prediction}])
    assert report["documents"][0]["decision"] == "technical_failure"


def test_sends_contract_errors_and_unknown_total_to_review() -> None:
    """Contract errors and an unverifiable total both block acceptance."""
    assert _build_report("[]")[1]["decision"] == "needs_review"
    output = copy.deepcopy(F1)
    output["totals"]["grand_total"] = None
    assert _build_report(output)[1]["decision"] == "needs_review"


def test_counts_missing_row() -> None:
    """A missing row is a false negative and a critical error."""
    output = copy.deepcopy(F1)
    del output["lines"][1]
    summary, document = _build_report(output)
    assert "missing_row" in {error["kind"] for error in document["errors"]}
    assert (summary["rows"]["false_negatives"], summary["rows"]["false_positives"]) == (1, 0)


def test_counts_extra_row() -> None:
    """An extra row is a false positive with unsupported values."""
    output = copy.deepcopy(F1)
    output["lines"].append(copy.deepcopy(output["lines"][1]))
    summary, document = _build_report(output)
    assert "extra_row" in {error["kind"] for error in document["errors"]}
    assert (summary["rows"]["false_negatives"], summary["rows"]["false_positives"]) == (0, 1)
    assert summary["fields"]["lines.quantity"]["unsupported_values"] == 1


def test_matches_reordered_rows() -> None:
    """Rows in another order are matched by product code."""
    output = copy.deepcopy(F1)
    output["lines"].reverse()
    summary, document = _build_report(output)
    assert document["errors"] == []
    assert summary["rows"]["true_positives"] == 2


def test_detects_values_swapped_between_rows() -> None:
    """Swapping the codes of two rows is an error."""
    output = copy.deepcopy(F1)
    output["lines"][0]["product_code"], output["lines"][1]["product_code"] = "B", "A"
    summary, document = _build_report(output)
    assert summary["rows"]["true_positives"] == 0
    assert document["has_critical_error"]


def test_counts_invented_value() -> None:
    """A value absent from the reference is a false positive and unsupported."""
    output = copy.deepcopy(F1)
    output["receiver"]["tax_id"] = "999999999-4"
    summary, document = _build_report(output)
    scores = summary["fields"]["receiver.tax_id"]
    assert (scores["false_positives"], scores["unsupported_values"], scores["false_negatives"]) == (1, 1, 0)
    assert document["has_critical_error"]


def test_separates_unreadable_fields() -> None:
    """Unreadable reference fields stay out of value scores."""
    reference = copy.deepcopy(F1)
    reference["field_states"] = {"/header/due_date": "unreadable"}
    abstained, _ = _build_report(F1, reference)
    assert abstained["fields"]["header.due_date"]["unreadable_abstentions"] == 1
    output = copy.deepcopy(F1)
    output["header"]["due_date"] = "2027-01-01"
    guessed, _ = _build_report(output, reference)
    scores = guessed["fields"]["header.due_date"]
    assert scores["unreadable_unsupported_values"] == 1 and scores["false_positives"] == 0


def test_separates_exact_and_normalized_matches() -> None:
    """Case, accents, spaces and decimal zeros match only after normalization."""
    output = copy.deepcopy(F1)
    output["issuer"]["name"] = "  PROVEEDOR   ejémplo "
    output["totals"]["grand_total"] = "171500.00"
    summary, document = _build_report(output)
    assert document["errors"] == []
    assert summary["fields"]["issuer.name"]["normalized_only_matches"] == 1
    assert summary["fields"]["totals.grand_total"]["exact_matches"] == 0


@pytest.mark.parametrize(("reference", "predicted", "is_same"), [
    ("999.999.999-4", "999999999", True),
    ("999999999", "999999999-4", True),
    ("999999999-4", "9999999994", True),
    ("999999999-4", "999999999-5", False),
    ("999999999", "999999998", False),
])
def test_compares_tax_identifiers(reference: str, predicted: str, is_same: bool) -> None:
    """Punctuation and a one-sided check digit are ignored."""
    assert compare_tax_identifiers(reference, predicted) is is_same


def test_applies_tolerance_and_document_discount() -> None:
    """Tolerance is opt-in and a discount may already be inside the subtotal."""
    output = copy.deepcopy(F1)
    output["totals"]["discount_total"] = "1000"
    assert {check["status"] for check in check_invoice_arithmetic(output)} == {"passed"}
    output["totals"]["grand_total"] = "171501"
    assert check_invoice_arithmetic(output)[-1]["status"] == "failed"
    assert check_invoice_arithmetic(output, Decimal("1"))[-1]["status"] == "passed"


def test_computes_latency_percentiles() -> None:
    """Median and nearest-rank p95."""
    assert compute_latency_summary(list(range(1, 21))) == {"count": 20, "median_seconds": 10.5, "p95_seconds": 19.0}


def test_writes_grouped_report_from_command(tmp_path: Path) -> None:
    """The command writes a report with groups and latency."""
    references, predictions, report_path = tmp_path / "r.jsonl", tmp_path / "p.jsonl", tmp_path / "report.json"
    references.write_text("".join(
        json.dumps({"id": case_id, "reference": F1, "groups": {"country": country}}) + "\n"
        for case_id, country in (("a", "CO"), ("b", "MX"))))
    predictions.write_text(json.dumps({"id": "a", "output": F1, "seconds": 1.5}) + "\n")
    assert run_evaluation_command([str(references), str(predictions), "--output", str(report_path)]) == 0
    report = json.loads(report_path.read_text())
    assert report["summary"]["technical_failure"] == 1
    assert report["summary"]["latency"]["median_seconds"] == 1.5
    assert report["groups"]["country"]["CO"]["coverage"]["value"] == 1.0


@pytest.mark.parametrize("rows", [[{"id": "a"}, {"id": "a"}], [{"id": "z"}]])
def test_rejects_duplicate_and_unknown_ids(tmp_path: Path, rows: list, capsys: pytest.CaptureFixture) -> None:
    """Duplicate or unknown ids are a clear input error."""
    references, predictions = tmp_path / "r.jsonl", tmp_path / "p.jsonl"
    references.write_text(json.dumps({"id": "a", "reference": F1}) + "\n")
    predictions.write_text("".join(json.dumps(row) + "\n" for row in rows))
    arguments = [str(references), str(predictions), "--output", str(tmp_path / "o.json")]
    assert run_evaluation_command(arguments) == 2
    assert "Input error" in capsys.readouterr().err
