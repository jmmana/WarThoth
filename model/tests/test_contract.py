import json
from pathlib import Path

import pytest

from warthoth_lab.contract.list_contract_errors import SCHEMA_PATH, list_contract_errors

SCHEMAS = Path(__file__).parents[2] / "schemas" / "invoice-extraction"
EXAMPLES = sorted((SCHEMAS / "examples").glob("*.json"))


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda path: path.stem)
def test_examples_follow_the_contract(path):
    assert list_contract_errors(json.loads(path.read_text(encoding="utf-8"))) == []


def test_packaged_schema_matches_the_published_one():
    assert SCHEMA_PATH.read_bytes() == (SCHEMAS / "v0.1.json").read_bytes()


@pytest.mark.parametrize("amount", ["171.500,00", "$171500", "1,500", 171500, ""])
def test_rejects_amounts_that_are_not_contract_decimals(amount):
    extraction = json.loads(EXAMPLES[0].read_text(encoding="utf-8"))
    extraction["totals"]["grand_total"] = amount
    assert any("/totals/grand_total" in error for error in list_contract_errors(extraction))
