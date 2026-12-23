"""Checks of the conversion of photographed datasets, with invented labels."""

import io
import json
from zipfile import ZipFile

import pytest

from warthoth_lab.contract.list_contract_errors import list_contract_errors
from warthoth_lab.public_data.convert_photo_dataset import convert_photo_dataset
from warthoth_lab.public_data.convert_portuguese_label import convert_portuguese_label
from warthoth_lab.public_data.convert_receiptbench_label import convert_receiptbench_label
from warthoth_lab.public_data.convert_template_invoice import convert_template_invoice
from warthoth_lab.training.build_training_answer import build_training_answer


def build_receipt(**changes) -> dict:
    """Build an invented ReceiptBench label."""
    return {"type": "other", "std_total": "1,011.00", "seller_name": ["Tienda Inventada "], "invoice_number": "A-1",
            "tax_number": "", "std_invoice_time": "2026-01-15", "std_curr": "MXN", "place": "Mexico-Ciudad",
            "detail": [{"content": "Pan  dulce", "amount": "1,000.00", "ifTax": False},
                       {"content": "IVA", "amount": "11.00", "ifTax": True}]} | changes


def build_portuguese(**changes) -> dict:
    """Build an invented Portuguese label."""
    return {"company": "loja inventada", "date": "2026-01-15", "address": "x", "total": "12,50", "iva_amount": "",
            "invoice_number": "FS 1/1", "nif_buyer": "", "nif_seller": "999999999"} | changes


def test_receipt_keeps_only_what_is_annotated():
    reference, omitted, country = convert_receiptbench_label(build_receipt())
    assert list_contract_errors(reference) == [] and country == "MX"
    answer = json.loads(build_training_answer(reference, omitted))
    assert answer == {
        "header": {"number": "A-1", "issue_date": "2026-01-15", "currency": "MXN"},
        "issuer": {"name": "Tienda Inventada"}, "lines": [{"description": "Pan dulce", "taxable_base": "1000.00"}],
        "totals": {"tax_total": "11.00", "grand_total": "1011.00"}}


@pytest.mark.parametrize("item", [
    {"content": "2 Pan", "amount": "1,000.00", "ifTax": False},
    {"content": "Service Charge", "amount": "1,000.00", "ifTax": False},
    {"content": "Pan", "amount": "900.00", "ifTax": False}, {"content": "Pan", "amount": "?", "ifTax": False}])
def test_doubtful_lines_are_not_asked_for(item):
    label = build_receipt()
    label["detail"][0] = item
    reference, omitted, _ = convert_receiptbench_label(label)
    assert "lines" in omitted and reference["lines"] == []


@pytest.mark.parametrize("changes", [{"type": "plane"}, {"std_total": ""}, {"seller_name": []}, {"std_total": "-3.81"}])
def test_other_documents_are_left_out(changes):
    assert convert_receiptbench_label(build_receipt(**changes)) is None


def test_portuguese_label():
    reference, omitted = convert_portuguese_label(build_portuguese())
    assert list_contract_errors(reference) == [] and reference["totals"]["grand_total"] == "12.50"
    assert json.loads(build_training_answer(reference, omitted)) == {
        "header": {"number": "FS 1/1", "issue_date": "2026-01-15"}, "issuer": {"tax_id": "999999999"}, "receiver": {},
        "totals": {"grand_total": "12.50"}}
    assert convert_portuguese_label(build_portuguese(total="?")) is None


@pytest.mark.parametrize("tax,expected", [("2,28", "2.28"), ("0,58", None)])
def test_tax_of_only_one_of_two_rates_is_not_asked_for(tax, expected):
    reference, omitted = convert_portuguese_label(build_portuguese(total="12,20", iva_amount=tax))
    assert reference["totals"]["tax_total"] == expected
    assert ("totals.tax_total" in omitted) == (expected is None)


def test_test_sellers_stay_out_of_training(tmp_path):
    image = pytest.importorskip("PIL.Image")
    for record, sellers in (("7213544", ["1"]), ("6371710", ["1", "2"])):
        (tmp_path / record).mkdir()
        with (ZipFile(tmp_path / record / "1_Images.zip", "w") as photos,
              ZipFile(tmp_path / record / "2_Annotations_Json.zip", "w") as labels):
            for seller in sellers:
                buffer = io.BytesIO()
                image.new("RGB", (4000, 10), (int(record) % 255, int(seller), 0)).save(buffer, "PNG")
                photos.writestr(f"1_Images/{seller}.jpg", buffer.getvalue())
                labels.writestr(f"2_Annotations_Json/{seller}.txt", json.dumps(build_portuguese(nif_seller=seller)))
    assert convert_photo_dataset("invoices-receipts-pt", tmp_path, tmp_path / "out") == {"test": 2, "train": 1}
    rows = [json.loads(line) for line in (tmp_path / "out" / "manifest.jsonl").open()]
    assert [row["groups"]["issuer"] for row in rows if row["split"] == "train"] == ["2"]
    assert image.open(tmp_path / "out" / rows[0]["images"][0]).size[0] == 2200


def test_template_invoice():
    label = {"header": {"invoice_no": "1", "invoice_date": "02/23/2021", "seller": "x", "client": "y",
                        "seller_tax_id": "900-00-0000", "client_tax_id": "900-00-0001"},
             "items": [{"item_desc": "Mesa", "item_qty": "3,00", "item_net_price": "850,00",
                        "item_net_worth": "2 550,00", "item_vat": "10%", "item_gross_worth": "2 805,00"}],
             "summary": {"total_net_worth": "$ 2 550,00", "total_vat": "$ 255,00", "total_gross_worth": "$ 2 805,00"}}
    reference, omitted = convert_template_invoice(label)
    assert list_contract_errors(reference) == [] and reference["header"]["issue_date"] == "2021-02-23"
    assert json.loads(build_training_answer(reference, omitted))["lines"] == [{
        "description": "Mesa", "quantity": "3.00", "unit_price": "850.00", "taxable_base": "2550.00",
        "taxes": [{"rate": "10"}], "line_total": "2805.00"}]
    label["items"][0]["item_vat"] = "?"
    assert convert_template_invoice(label) is None


def test_cord_label_keeps_only_safe_values():
    """Rupiah marks are thousands, and receipts with nested products are left out."""
    from warthoth_lab.public_data.convert_cord_label import convert_cord_label

    label = {"menu": {"nm": "DONAT", "unitprice": "@11000", "cnt": "2X", "price": "22,000"},
             "sub_total": {"subtotal_price": "22.000"}, "total": {"total_price": "Rp 22.000,00"}}
    reference, omitted = convert_cord_label(label)
    line = reference["lines"][0]
    assert (line["quantity"], line["unit_price"], line["line_total"]) == ("2", "11000", "22000")
    assert reference["totals"]["grand_total"] == "22000" and "issuer" in omitted
    assert convert_cord_label({**label, "menu": {**label["menu"], "sub": {"nm": "EXTRA"}}}) is None


def test_receipt_fields_follow_the_country():
    """Dates follow the country, and a quantity of one is not invented."""
    from warthoth_lab.public_data.convert_receipt_fields import convert_receipt_fields

    fields = {"locale": "US", "merchant": "SAMPLE SHOP", "tax_id": None, "date": "03/18/2021", "receipt_no": "4-1",
              "lines": [{"name": "A", "qty": 1, "unit_price": 5.99, "total": 5.99},
                        {"name": "B", "qty": 2, "unit_price": 1.5, "total": 3.0}],
              "subtotal": 8.99, "taxes": [{"label": "TAX", "rate": 0.07, "amount": 0.63}], "total": 9.62}
    reference, _, country, tax_name = convert_receipt_fields(fields)
    assert (country, tax_name, reference["header"]["issue_date"]) == ("US", "TAX", "2021-03-18")
    assert [line["quantity"] for line in reference["lines"]] == [None, "2"]
    assert reference["header_taxes"][0]["rate"] is None
