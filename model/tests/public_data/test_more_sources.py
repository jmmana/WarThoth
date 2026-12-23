"""Checks of the conversion of Argentine invoices and WildReceipt, with invented labels."""

import io
import json

import pytest
from PIL import Image

from warthoth_lab.contract.list_contract_errors import list_contract_errors
from warthoth_lab.public_data.convert_photo_dataset import convert_photo_dataset
from warthoth_lab.public_data.convert_wildreceipt_label import convert_wildreceipt_label
from warthoth_lab.public_data.write_photo_manifest import write_photo_manifest

_ITEM = {"codigo": "A-1", "descripcion": "Pan", "cantidad": 2.0, "unidad": "kg", "precio_unitario": 50.0,
         "importe_bonificacion": 0.0, "subtotal": 100.0}


@pytest.mark.parametrize("kind,field", [("A", "taxable_base"), ("B", "line_total")])
def test_argentine_line_amount_depends_on_the_type(tmp_path, kind, field):
    label = {"documento_id": "1-2", "tipo_comprobante": kind, "fecha_emision": "2026-01-02", "moneda": "ARS",
             "emisor": {"razon_social": "Inventada", "cuit": "1"}, "items": [_ITEM],
             "receptor": {"razon_social": "Imaginaria", "documento_numero": "2"},
             "importes": {"importe_neto": 100.0, "impuestos_total": 21.0, "importe_bruto": 121.0}}
    (tmp_path / "jpg").mkdir()
    photo = io.BytesIO()
    Image.new("RGB", (20, 20), "white").save(photo, "JPEG")
    (tmp_path / "jpg" / "1-2.jpg").write_bytes(photo.getvalue())
    (tmp_path / "facturas.json").write_text(json.dumps([label]))
    assert sum(convert_photo_dataset("facturas-argentinas", tmp_path, tmp_path / "out").values()) == 1
    row = json.loads((tmp_path / "out" / "manifest.jsonl").read_text())
    line = row["reference"]["lines"][0]
    assert list_contract_errors(row["reference"]) == [] and row["country"] == "AR"
    assert line[field] == "100.00" and line["quantity"] == "2"
    assert ("lines.line_total" if kind == "A" else "lines.taxable_base") in row["omitted_fields"]


def build_receipt(**texts) -> list[dict]:
    """Build invented WildReceipt annotations."""
    labels = {"date": 7, "subtotal": 17, "tax": 19, "tip": 21, "total": 23}
    return [{"label": labels[name], "text": text} for name, text in texts.items()]


@pytest.mark.parametrize("texts,date,subtotal", [
    ({"date": "3/17/2026", "subtotal": "10.00", "tax": "$1.00", "total": "$11.00"}, "2026-03-17", "10.00"),
    ({"date": "4/8/2026", "subtotal": "10.00", "tax": "1.00", "total": "11.00"}, None, "10.00"),
    ({"date": "16AUG2026", "subtotal": "10.00", "tax": "2.00", "total": "11.00"}, "2026-08-16", None)])
def test_receipt_keeps_only_certain_values(texts, date, subtotal):
    reference, omitted = convert_wildreceipt_label(build_receipt(**texts))
    assert list_contract_errors(reference) == [] and reference["totals"]["grand_total"] == "11.00"
    assert reference["header"]["issue_date"] == date and ("header.issue_date" in omitted) == (date is None)
    assert reference["totals"]["subtotal"] == subtotal and ("totals.subtotal" in omitted) == (subtotal is None)


def test_receipt_without_clear_total_is_left_out():
    assert convert_wildreceipt_label(build_receipt(date="3/17/2026", total="590")) is None


def test_documents_with_the_same_name_keep_their_own_image(tmp_path):
    """A repeated name must not leave two labels pointing to one image."""
    def build_document(shade: int) -> dict:
        """Build a document whose image has one shade."""
        photo = io.BytesIO()
        Image.new("RGB", (20, 20), (shade, shade, shade)).save(photo, "PNG")
        return {"id": "same", "read_image": photo.getvalue, "reference": {}, "omitted_fields": [], "country": None,
                "seller": "x", "layout": "x"}
    write_photo_manifest([build_document(0), build_document(200)], tmp_path)
    rows = [json.loads(line) for line in (tmp_path / "manifest.jsonl").read_text().splitlines()]
    assert [row["id"] for row in rows] == ["same", "same-2"]
    assert Image.open(tmp_path / rows[0]["images"][0]).getpixel((5, 5))[0] < 50
