import copy
import json
from pathlib import Path

import pytest

from warthoth_lab.evaluation.build_case_result import build_case_result

F1 = json.loads((Path(__file__).parents[3] / "schemas/invoice-extraction/examples/f1-two-rates.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("pointer", ["/lines", "/header/number", "/header/currency", "/header/issue_date", "/issuer/tax_id"])
def test_prediction_without_an_essential_part_goes_to_review(pointer):
    predicted = copy.deepcopy(F1)
    if pointer == "/lines":
        predicted["lines"] = []
    else:
        section, name = pointer[1:].split("/")
        predicted[section][name] = None
    result = build_case_result({"id": "case", "reference": F1, "prediction": {"output": predicted}})
    assert (result["decision"], result["missing_essentials"]) == ("needs_review", [pointer])


def test_a_unit_price_without_its_quantity_goes_to_review():
    predicted = copy.deepcopy(F1)
    predicted["lines"][0]["quantity"] = None
    result = build_case_result({"id": "case", "reference": F1, "prediction": {"output": predicted}})
    assert (result["decision"], result["missing_essentials"]) == ("needs_review", ["/lines/0/quantity"])


def test_a_lost_line_goes_to_review_even_without_line_bases():
    complete = copy.deepcopy(F1)
    for line in complete["lines"]:
        line["taxable_base"] = None
    assert build_case_result({"id": "case", "reference": complete, "prediction": {"output": complete}})[
        "decision"] == "auto_accepted"
    predicted = copy.deepcopy(complete)
    predicted["lines"].pop()
    result = build_case_result({"id": "case", "reference": complete, "prediction": {"output": predicted}})
    assert result["decision"] == "needs_review"
    assert [check["name"] for check in result["checks"] if check["status"] == "failed"].count("/lines") == 1


def test_a_unit_code_read_as_the_quantity_goes_to_review():
    complete = copy.deepcopy(F1)
    for line in complete["lines"]:
        line["taxable_base"] = None
    predicted = copy.deepcopy(complete)
    predicted["lines"][0]["quantity"] = "94"
    result = build_case_result({"id": "case", "reference": complete, "prediction": {"output": predicted}})
    assert result["decision"] == "needs_review"
    assert "/lines/0/line_total" in [check["name"] for check in result["checks"] if check["status"] == "failed"]
