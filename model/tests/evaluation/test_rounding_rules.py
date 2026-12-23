import copy
import json
from decimal import Decimal
from pathlib import Path

from warthoth_lab.evaluation.build_case_result import build_case_result

F1 = json.loads((Path(__file__).parents[3] / "schemas/invoice-extraction/examples/f1-two-rates.json").read_text(encoding="utf-8"))


def build_result(reference, predicted, tolerance="1"):
    return build_case_result({"id": "case", "reference": reference, "prediction": {"output": predicted}}, Decimal(tolerance))


def test_tolerance_never_hides_a_misread_amount():
    predicted = copy.deepcopy(F1)
    predicted["totals"]["grand_total"] = "171501"
    result = build_result(F1, predicted)
    assert (result["decision"], result["has_critical_error"]) == ("auto_accepted", True)


def test_total_is_checked_with_lines_when_the_page_prints_no_subtotal():
    reference = copy.deepcopy(F1)
    reference["totals"].update(subtotal=None, tax_total=None)
    assert build_result(reference, reference, "0")["decision"] == "auto_accepted"
    predicted = copy.deepcopy(reference)
    predicted["totals"]["grand_total"] = "181500"
    assert build_result(reference, predicted, "0")["decision"] == "needs_review"


def test_document_tax_allows_one_rounding_per_line():
    reference = copy.deepcopy(F1)
    reference["header_taxes"][0]["taxable_base"] = "99990"
    assert build_result(reference, reference)["decision"] == "auto_accepted"
    assert build_result(reference, reference, "0")["decision"] == "needs_review"


def test_total_is_checked_with_line_totals_when_the_page_prints_nothing_else():
    reference = copy.deepcopy(F1)
    reference["totals"].update(subtotal=None, tax_total=None)
    for line in reference["lines"]:
        line.update(taxable_base=None, taxes=[])
    reference["header_taxes"] = []
    assert build_result(reference, reference, "0")["decision"] == "auto_accepted"
    predicted = copy.deepcopy(reference)
    predicted["lines"][0]["line_total"] = "118000"
    assert build_result(reference, predicted, "0")["decision"] == "needs_review"
