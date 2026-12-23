import json
from pathlib import Path

import pytest

from warthoth_lab.contract.list_contract_errors import list_contract_errors
from warthoth_lab.standard.build_internal_document import build_internal_document
from warthoth_lab.standard.build_standard_invoice import build_standard_invoice
from warthoth_lab.standard.detect_country import detect_country
from warthoth_lab.standard.list_standard_errors import STANDARD_SCHEMA_PATH, list_standard_errors
from warthoth_lab.standard.map_standard_path import map_standard_path
from warthoth_lab.standard.parse_country_code import parse_country_code

SCHEMAS = Path(__file__).parents[3] / "schemas"
INTERNAL = sorted((SCHEMAS / "invoice-extraction" / "examples").glob("*.json"))
CODES = ("IVA", "INC", "ICA", "RET_IVA", "RET_FUENTE", "RET_ICA", "OTHER")


def read_example() -> dict:
    return json.loads(INTERNAL[0].read_text(encoding="utf-8"))


@pytest.mark.parametrize("path", INTERNAL, ids=lambda path: path.stem)
def test_round_trip_loses_nothing(path):
    document = json.loads(path.read_text(encoding="utf-8")) | {"field_states": {}}
    document["header_taxes"] = [{"code": code, "rate": "1", "taxable_base": None, "amount": "2",
                                 "is_withholding": code.startswith("RET_")} for code in CODES]
    invoice = build_standard_invoice(document, "CO")
    assert list_standard_errors(invoice) == []
    assert build_internal_document(invoice) == document


def test_country_fields_depend_on_the_country_and_are_never_invented():
    document, values = read_example(), {"cufe": "abc", "unknown": "x"}
    assert build_standard_invoice(document, "CO", values)["country_fields"] == {"cufe": "abc", "dian_resolution": None}
    assert build_standard_invoice(document, "MX", values)["country_fields"] == {}
    assert build_standard_invoice(document, None, values)["country_fields"] == {}
    note = document | {"family": "credit_note"}
    assert build_standard_invoice(note, "CO", {"cude": "n"})["country_fields"] == {"cude": "n"}


@pytest.mark.parametrize("country,name", [("CO", "IVA"), ("MX", "IVA"), ("FR", None), (None, None)])
def test_vat_keeps_its_type_and_only_a_known_local_name(country, name):
    document = read_example()
    document["header_taxes"] = [{"code": "IVA", "rate": "19", "taxable_base": None, "amount": None,
                                 "is_withholding": False}]
    tax = build_standard_invoice(document, country)["taxes"][0]
    assert (tax["type"], tax["name"]) == ("vat", name)
    assert build_internal_document(build_standard_invoice(document, country)) == document | {"field_states": {}}


def test_foreign_tax_names_are_read_by_type():
    invoice = build_standard_invoice(read_example(), "FR")
    invoice["taxes"] = [{"type": "vat", "name": "TVA", "rate": "20", "taxable_base": None, "amount": None}]
    document = build_internal_document(invoice)
    assert document["header_taxes"][0]["code"] == "IVA" and list_contract_errors(document) == []


@pytest.mark.parametrize("path,expected", [
    ("/header/number", "/number"), ("/totals/grand_total", "/totals/total"), ("/lines/0/line_total", "/lines/0/total"),
    ("/header_taxes/1/amount", "/taxes/1/amount"), ("/family", "/document_type"), ("/issuer/tax_id", "/issuer/tax_id"),
    ("/lines/0/taxes/0/code", "/lines/0/taxes/0/type"), ("/lines", "/lines"), ("free text", "free text")])
def test_paths_use_the_standard_names(path, expected):
    assert map_standard_path(path) == expected


def test_country_detection_and_parsing():
    document = read_example()
    for currency, country in (("COP", "CO"), ("MXN", "MX"), ("USD", None), (None, None)):
        document["header"]["currency"] = currency
        assert detect_country(document) == country
    assert parse_country_code(" co ") == "CO"
    for text in ("", "COL", "C1", "ñu"):
        with pytest.raises(ValueError):
            parse_country_code(text)


def test_packaged_schema_and_examples_match_the_published_ones():
    assert STANDARD_SCHEMA_PATH.read_bytes() == (SCHEMAS / "invoice" / "v1.0.json").read_bytes()
    examples = sorted((SCHEMAS / "invoice" / "examples").glob("*.json"))
    assert examples
    for path in examples:
        assert list_standard_errors(json.loads(path.read_text(encoding="utf-8"))) == []
