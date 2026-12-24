"""Listing of the generated invoices of one summary template, published by katanaml."""

import json
from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path

from .build_certain_date import build_certain_date
from .convert_template_invoice import convert_template_invoice


def _check_arithmetic(reference: dict) -> bool:
    """Check every line and the totals, allowing one cent of rounding."""
    cent, totals = Decimal("0.01"), {name: Decimal(value) for name, value in reference["totals"].items() if value}
    lines = reference["lines"]
    return (all(abs(Decimal(line["quantity"]) * Decimal(line["unit_price"]) - Decimal(line["taxable_base"])) <= cent
                for line in lines)
            and abs(sum(Decimal(line["taxable_base"]) for line in lines) - totals["subtotal"]) <= cent
            and abs(totals["subtotal"] + totals["tax_total"] - totals["grand_total"]) <= cent)


def list_katanaml_invoices(source: Path) -> Iterator[dict]:
    """List the invoices of the training file of the source; all share one template, so none validates."""
    import pyarrow.parquet

    for path in sorted(source.rglob("train-*.parquet")):
        for batch in pyarrow.parquet.ParquetFile(path).iter_batches(batch_size=50, columns=["image", "ground_truth"]):
            for row in batch.to_pylist():
                label = json.loads(row["ground_truth"])["gt_parse"]
                is_complete = {"header", "items", "summary"} <= set(label)
                converted = convert_template_invoice(label) if is_complete else None
                if converted is None or not _check_arithmetic(converted[0]):
                    continue
                reference, omitted = converted
                month, day, year = map(int, label["header"]["invoice_date"].split("/"))
                if build_certain_date(day, month, year) is None:
                    reference["header"]["issue_date"] = None
                    omitted = [*omitted, "header.issue_date"]
                yield {"id": f"kt-{reference['header']['number']}", "reference": reference, "omitted_fields": omitted,
                       "read_image": lambda row=row: row["image"]["bytes"], "country": None, "split": "train",
                       "seller": reference["issuer"]["tax_id"], "layout": "generator:summary"}
