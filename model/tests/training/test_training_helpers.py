"""Checks of the training answer and the learning rate."""

import json

from warthoth_lab.inference.build_contract_document import build_contract_document
from warthoth_lab.inference.parse_model_json import parse_model_json
from warthoth_lab.training.build_training_answer import build_training_answer
from warthoth_lab.training.compute_learning_rate import compute_learning_rate


def test_answer_returns_to_the_same_contract():
    """A perfectly learned answer gives back the reference."""
    reference = build_contract_document({"header": {"number": "FE-1", "currency": "COP"}, "lines": [
        {"description": "Café", "quantity": "2", "line_total": "1190.50"}], "totals": {"grand_total": "1190.50"}})
    answer = build_training_answer(reference)
    assert "schema_version" not in json.loads(answer)
    assert build_contract_document(parse_model_json(answer)) == reference


def test_learning_rate_warms_up_and_decays():
    """The rate peaks after the warmup and ends at a tenth."""
    assert compute_learning_rate(0.0, 1.0) < 0.1
    assert abs(compute_learning_rate(0.03, 1.0) - 1.0) < 1e-9
    assert abs(compute_learning_rate(1.0, 1.0) - 0.1) < 1e-9
