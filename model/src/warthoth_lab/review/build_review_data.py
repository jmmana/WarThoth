"""Data of the review page, with every verdict taken from the evaluator."""

from decimal import Decimal
from pathlib import Path

from ..evaluation.build_evaluation_report import build_evaluation_report
from ..evaluation.load_evaluation_cases import load_evaluation_cases
from ..evaluation.read_jsonl_rows import read_jsonl_rows


def build_review_data(manifest_path: Path, models: dict[str, Path], tolerance: Decimal) -> dict:
    """Build invoices and one evaluation report per model."""
    rows = read_jsonl_rows(manifest_path)
    if not rows:
        raise ValueError("the manifest has no invoices")
    invoices = []
    for case_id, row in rows.items():
        images = row.get("images")
        if not isinstance(images, list) or not all(isinstance(image, str) for image in images):
            raise ValueError(f"manifest '{case_id}': 'images' must be a list of paths")
        degradation = row.get("degradation")
        image_type = degradation.get("name") if isinstance(degradation, dict) else degradation
        layout = row.get("layout") or (row.get("groups") or {}).get("layout")
        invoices.append({"id": case_id, "reference": row.get("reference"), "images": images,
                         "layout": str(layout or "sin dato"), "image_type": str(image_type or "sin dato"),
                         "results": {}})
    reports = {}
    for name, predictions_path in models.items():
        cases = load_evaluation_cases(manifest_path, predictions_path)
        for case, invoice in zip(cases, invoices):
            case["groups"] = {"layout": invoice["layout"], "image_type": invoice["image_type"]}
        report = build_evaluation_report(cases, tolerance)
        for case, invoice, result in zip(cases, invoices, report["documents"]):
            invoice["results"][name] = {**result, "prediction": case["prediction"]}
        reports[name] = report
    return {"invoices": invoices, "reports": reports, "models": list(models)}
