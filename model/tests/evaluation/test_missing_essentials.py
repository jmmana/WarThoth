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
