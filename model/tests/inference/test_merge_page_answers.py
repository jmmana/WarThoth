"""Checks of the union of page answers, with fictional values only."""

from warthoth_lab.inference.merge_page_answers import merge_page_answers

LINE = {"description": "Resma", "quantity": "2", "unit_price": "10", "total": "20"}


def test_pages_are_joined_without_notes_taken_for_lines():
    first = {"number": "F1", "issuer": {"name": "Papel Fantasma", "tax_id": None}, "lines": [LINE],
             "taxes": [{"type": "vat", "amount": None}], "totals": {"subtotal": "20", "total": "20"}}
    second = {"number": None, "issuer": {"name": "Otro", "tax_id": "000111"},
              "lines": [{"description": "Nota legal", "quantity": None}, {**LINE, "description": "Tinta"}],
              "taxes": [{"type": "vat", "amount": "6"}], "totals": {"subtotal": None, "total": "46"}}
    merged = merge_page_answers([first, second])
    assert merged["number"] == "F1" and merged["issuer"] == {"name": "Papel Fantasma", "tax_id": None}
    assert [line["description"] for line in merged["lines"]] == ["Resma", "Tinta"]
    assert merged["taxes"] == [{"type": "vat", "amount": "6"}]
    assert merged["totals"] == {"subtotal": "20", "total": "46"}


def test_a_missing_id_comes_from_a_page_that_names_the_same_company():
    pages = [{"issuer": {"name": "Papel Fantasma", "tax_id": None}}, {"issuer": {"name": "PAPEL FANTASMA", "tax_id": "000111"}}]
    assert merge_page_answers(pages)["issuer"] == {"name": "Papel Fantasma", "tax_id": "000111"}
