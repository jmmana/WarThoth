"""Checks of the conversion of SROIE, Brazilian and FATURA header-only documents, with invented values."""

import pytest

from warthoth_lab.contract.list_contract_errors import list_contract_errors
from warthoth_lab.public_data.convert_brazilian_label import convert_brazilian_label
from warthoth_lab.public_data.convert_fatura_label import convert_fatura_label
from warthoth_lab.public_data.convert_sroie_entities import convert_sroie_entities
from warthoth_lab.public_data.is_cnpj_valid import is_cnpj_valid


@pytest.mark.parametrize("date,expected", [("25/12/2026", "2026-12-25"), ("02/12/2026", None),
                                           ("14 MAR 2026", "2026-03-14"), ("25-12-26", "2026-12-25")])
def test_sroie_keeps_only_certain_dates(date, expected):
    entities = {"company": "TIENDA INVENTADA", "date": date, "total": "RM 1,234.50"}
    reference, omitted = convert_sroie_entities(entities, ["TIENDA INVENTADA", date, "TOTAL RM 1,234.50"])
    assert list_contract_errors(reference) == [] and reference["totals"]["grand_total"] == "1234.50"
    assert reference["header"]["issue_date"] == expected and ("header.issue_date" in omitted) == (expected is None)


def test_sroie_drops_a_total_that_is_not_printed():
    entities = {"company": "TIENDA INVENTADA", "date": "", "total": "9.00"}
    assert convert_sroie_entities(entities, ["TIENDA INVENTADA", "8.00"]) is None


def test_brazilian_receipt_needs_a_repeated_total_and_valid_check_digits():
    assert is_cnpj_valid("11222333000181") and not is_cnpj_valid("11222333000182")
    tokens = ["11.222.333/0001-81", "25/02/2026", "12,50", "12,50"]
    reference, omitted = convert_brazilian_label(tokens, ["cnpj", "data", "total", "O"])
    assert list_contract_errors(reference) == [] and reference["issuer"]["tax_id"] == "11.222.333/0001-81"
    assert reference["header"]["issue_date"] == "2026-02-25" and "lines" in omitted
    assert convert_brazilian_label(tokens[:3], ["cnpj", "data", "total"]) is None


def test_fatura_header_is_enough_only_when_asked():
    label = {"NUMBER": {"text": "INVOICE ID AB123"}, "DATE": {"text": "Date: 05-Mar-2026"}}
    assert convert_fatura_label(label) is None
    reference, omitted = convert_fatura_label(label, is_header_enough=True)
    assert reference["header"]["number"] == "AB123" and "totals.grand_total" in omitted
