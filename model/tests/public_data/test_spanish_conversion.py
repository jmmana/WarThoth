"""Checks of the conversion of invoices-es-synthetic, with an invented label."""

import json

from warthoth_lab.contract.list_contract_errors import list_contract_errors
from warthoth_lab.inference.build_extraction_prompt import build_extraction_prompt
from warthoth_lab.public_data.convert_spanish_invoice import convert_spanish_invoice
from warthoth_lab.training.build_training_answer import build_training_answer


def _build_example(**changes) -> tuple[dict, dict]:
    """Build an invented label and its metadata."""
    label = {"document_type": "factura", "invoice_number": "F-1", "issue_date": "2026-01-31", "currency": "EUR",
             "supplier": {"name": "Dragón Inventado S.L.", "tax_id": "B00000000"},
             "customer": {"name": None, "tax_id": None},
             "lines": [{"description": "Café", "quantity": "0.328", "unit_price": "3.12", "discount_pct": None,
                        "vat_rate": "10", "amount": "1.250"}],
             "withholding": {"rate": None, "amount": None}, "total": "1.38"}
    metadata = {"illegible": False, "unprinted": [], "prices_include_vat": False,
                "layout": {"tax_id_style": "plain"}}
    metadata |= {name: value for name, value in changes.items() if name in metadata}
    label |= {name: value for name, value in changes.items() if name in label}
    return label, metadata


def _collect_keys(value: object, prefix: str = "") -> set[str]:
    """Collect the dotted keys of nested objects."""
    if isinstance(value, list):
        return set().union(*(_collect_keys(item, prefix) for item in value)) if value else set()
    if not isinstance(value, dict):
        return set()
    return {prefix + name for name in value}.union(
        *(_collect_keys(item, f"{prefix}{name}.") for name, item in value.items()))


def test_reference_follows_the_contract():
    """The amount before taxes is the taxable base and decimals keep their value."""
    reference, _ = convert_spanish_invoice(*_build_example())
    assert not list_contract_errors(reference)
    assert reference["lines"][0]["taxable_base"] == "1.250"
    assert reference["lines"][0]["quantity"] == "0.328"
    assert reference["lines"][0]["line_total"] is None


def test_prompt_and_answer_have_the_same_fields():
    """The prompt asks for exactly what the answer gives, and never for an unannotated field."""
    reference, omitted = convert_spanish_invoice(*_build_example())
    template = build_extraction_prompt("Lead", omitted).split("\n", 1)[1].rsplit("\nRules:", 1)[0]
    answer = json.loads(build_training_answer(reference, omitted))
    assert _collect_keys(json.loads(template)) == _collect_keys(answer)
    assert "due_date" not in template and "product_code" not in template


def test_amount_with_taxes_is_the_line_total():
    """A receipt with taxes included fills the line total."""
    reference, omitted = convert_spanish_invoice(*_build_example(prices_include_vat=True))
    assert reference["lines"][0]["line_total"] == "1.250"
    assert "lines.taxable_base" in omitted


def test_unprinted_values_are_null():
    """Values the dataset fills in without being printed are not taught."""
    reference, _ = convert_spanish_invoice(*_build_example(unprinted=["lines.quantity", "lines.vat_rate"]))
    assert reference["lines"][0]["quantity"] is None
    assert reference["lines"][0]["taxes"] == []


def test_changed_identifiers_are_not_asked_for():
    """Identifiers whose dashes were removed are left out."""
    _, omitted = convert_spanish_invoice(*_build_example(layout={"tax_id_style": "dashed"}))
    assert "issuer.tax_id" in omitted


def test_pages_outside_the_contract_are_skipped():
    """Pages that are not invoices, unreadable or net of withholdings are skipped."""
    for changes in ({"document_type": "no_factura"}, {"illegible": True},
                    {"withholding": {"rate": "15", "amount": "2.00"}}):
        assert convert_spanish_invoice(*_build_example(**changes)) is None
