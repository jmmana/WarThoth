"""Tests of the review page, with invented data only."""

import json
from pathlib import Path

import pytest

from warthoth_lab.review.run_review_command import run_review_command

SCRIPT_TEXT = "<script>alert(1)</script>"
REFERENCE = {
    "schema_version": "0.1", "family": "invoice",
    "header": {"number": "FE-1", "issue_date": "2026-01-02", "due_date": None, "currency": "COP",
               "purchase_order_reference": None},
    "issuer": {"name": "Emisor Inventado", "tax_id": "999.999.999"},
    "receiver": {"name": "Receptor Inventado", "tax_id": "999.999.998"},
    "lines": [{"printed_line_number": None, "product_code": None, "description": "Producto inventado",
               "quantity": "2", "unit": None, "unit_price": "1000", "discount": None, "taxable_base": None,
               "line_total": "2000", "taxes": []}],
    "header_taxes": [],
    "totals": {"subtotal": "2000", "discount_total": None, "charge_total": None, "tax_total": None,
               "withholding_total": None, "grand_total": "2000"},
    "field_states": {},
}


def _write_rows(path: Path, rows: list[dict]) -> Path:
    """Write one JSON object per line."""
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    return path


def _build_inputs(folder: Path) -> tuple[Path, Path]:
    """Build a manifest of five cases and predictions that are right, wrong, broken, absent and hostile."""
    (folder / "page.png").write_bytes(b"not really an image")
    ids = ["ok", "total", "json", "absent", "script"]
    manifest = _write_rows(folder / "manifest.jsonl", [
        {"id": case_id, "images": ["page.png"], "reference": REFERENCE, "layout": "classic",
         "degradation": {"name": "scan"}} for case_id in ids])
    wrong = json.loads(json.dumps(REFERENCE))
    wrong["totals"]["grand_total"] = "2500"
    wrong["totals"]["subtotal"] = None
    wrong["lines"][0]["quantity"] = "3"
    hostile = json.loads(json.dumps(REFERENCE))
    hostile["issuer"]["name"] = SCRIPT_TEXT
    predictions = _write_rows(folder / "predictions.jsonl", [
        {"id": "ok", "output": REFERENCE}, {"id": "total", "output": wrong},
        {"id": "json", "output": "{" + SCRIPT_TEXT}, {"id": "script", "output": json.dumps(hostile)}])
    return manifest, predictions


def test_page_shows_counts_and_escapes_model_text(tmp_path):
    """The page counts with the evaluator, copies images and never carries model markup."""
    manifest, predictions = _build_inputs(tmp_path)
    output = tmp_path / "out"
    assert run_review_command([str(manifest), "--predictions", f"modelo={predictions}",
                               "--output", str(output)]) == 0
    page = (output / "index.html").read_text(encoding="utf-8")
    assert SCRIPT_TEXT not in page
    assert page.count("<script>") == 1
    assert "&lt;script&gt;alert(1)" in page
    assert "http://" not in page and "https://" not in page
    assert "2 de 5" in page
    assert "La respuesta no es un JSON válido." in page
    assert "No hay respuesta del modelo" in page
    assert "Facturas ficticias" not in page
    assert len(list((output / "images").iterdir())) == 5


def test_fictional_notice_appears_only_on_request(tmp_path):
    """The header states that invoices are fictitious only with the option."""
    manifest, predictions = _build_inputs(tmp_path)
    output = tmp_path / "out"
    run_review_command([str(manifest), "--predictions", f"modelo={predictions}", "--output", str(output),
                        "--fictional"])
    assert "Facturas ficticias" in (output / "index.html").read_text(encoding="utf-8")


def test_output_inside_a_repository_is_refused(tmp_path):
    """Nothing is written inside a git repository."""
    manifest, predictions = _build_inputs(tmp_path)
    (tmp_path / "repository" / ".git").mkdir(parents=True)
    output = tmp_path / "repository" / "out"
    with pytest.raises(SystemExit):
        run_review_command([str(manifest), "--predictions", f"modelo={predictions}", "--output", str(output)])
    assert not output.exists()


def test_unknown_prediction_id_is_an_input_error(tmp_path):
    """A prediction of another invoice stops the build."""
    manifest, _ = _build_inputs(tmp_path)
    predictions = _write_rows(tmp_path / "other.jsonl", [{"id": "nobody", "output": {}}])
    assert run_review_command([str(manifest), "--predictions", f"modelo={predictions}",
                               "--output", str(tmp_path / "out")]) == 2
