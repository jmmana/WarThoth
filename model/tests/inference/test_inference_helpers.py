"""Checks of the output normalization and the reading recall."""

from decimal import Decimal

import pytest

from warthoth_lab.contract.list_contract_errors import list_contract_errors
from warthoth_lab.inference.build_contract_document import build_contract_document
from warthoth_lab.inference.compute_reading_recall import compute_reading_recall
from warthoth_lab.inference.parse_model_json import parse_model_json
from warthoth_lab.inference.parse_printed_amount import parse_printed_amount
from warthoth_lab.inference.parse_printed_date import parse_printed_date


@pytest.mark.parametrize(("printed", "expected"), [
    ("$ 1.234.567,89", "1234567.89"), ("1,234,567.89", "1234567.89"), ("386.590", "386590"),
    ("37,5", "37.5"), ("0.125", "0.125"), ("19%", "19"), ("-1.500", "-1500"), ("1.234.567", "1234567"),
    (1190, "1190"), ("007", "7"), ("", None), ("N/A", None), (None, None), (True, None)])
def test_parse_printed_amount(printed, expected):
    """Amounts keep their value whatever the printed separators."""
    assert parse_printed_amount(printed) == expected


def test_rate_keeps_three_decimals():
    """A withholding rate such as 1.104 is never read as thousands."""
    assert parse_printed_amount("1,104 %", is_rate=True) == "1.104"


def test_trained_answers_keep_three_decimals():
    """Contract decimals from a trained model are never read as thousands."""
    line = {"lines": [{"description": "Cable", "quantity": "1.250"}]}
    assert build_contract_document(line, has_contract_format=True)["lines"][0]["quantity"] == "1.250"
    assert parse_printed_amount("(1.500)") == "-1500"
    assert parse_printed_amount(Decimal("1e999999999")) is None


def test_parse_printed_date():
    """Dates are read year first or day first and impossible dates are rejected."""
    assert parse_printed_date("05/08/2026") == "2026-08-05"
    assert parse_printed_date("2026-8-5") == "2026-08-05"
    assert parse_printed_date("31/02/2026") is None


def test_fenced_answer_becomes_valid_contract():
    """A fenced answer is read and an empty template never invents lines or taxes."""
    answer = parse_model_json('```json\n{"header": {"number": "FE-1"}, "lines": [{"description": "", "taxes": '
                              '[{"code": "", "rate": ""}]}], "totals": {"grand_total": "1.190"}}\n```')
    document = build_contract_document(answer)
    assert list_contract_errors(document) == []
    assert document["lines"] == [] and document["totals"]["grand_total"] == "1190"


def test_odd_answers_never_break_the_contract():
    """Wrong types become empty fields and cut answers stay unreadable."""
    for answer in ({}, {"header": [], "lines": "x", "totals": 3}, {"lines": [1, None], "issuer": "ACME"}):
        assert list_contract_errors(build_contract_document(answer)) == []
    assert parse_model_json('{"header": {"number": "FE-1"') is None


def test_reading_recall_needs_the_whole_amount():
    """A total is not found inside a longer number."""
    reference = build_contract_document({"header": {"number": "FE-1"}, "issuer": {"tax_id": "999.999.999-9"},
                                         "totals": {"grand_total": "1190.00"}})
    assert compute_reading_recall(reference, "FE 1 NIT 999999999-9 total 1.190")["totals"] == [1, 1]
    assert compute_reading_recall(reference, "total 11.190")["totals"] == [0, 1]
