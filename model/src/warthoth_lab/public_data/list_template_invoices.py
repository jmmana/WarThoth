"""Listing of the full invoices inside the invoices-and-receipts_ocr parquet files."""

import ast
import json
from collections.abc import Iterator
from pathlib import Path

from .convert_template_invoice import convert_template_invoice


def _read_label(text: str) -> dict:
    """Read a label written as JSON or as a Python literal, one or two levels deep."""
    value = json.loads(text)["json"]
    for _ in range(2):
        if isinstance(value, str):
            try:
                value = json.loads(value)
            except ValueError:
                try:
                    value = ast.literal_eval(value)
                except (ValueError, SyntaxError):
                    return {}
    return value if isinstance(value, dict) else {}


def list_template_invoices(source: Path) -> Iterator[dict]:
    """List every usable invoice; all share one template, so all of them belong to training."""
    import pyarrow.parquet as parquet

    numbers = set()
    for path in sorted(source.rglob("*.parquet")):
        for batch in parquet.ParquetFile(path).iter_batches(batch_size=64, columns=["image", "parsed_data"]):
            for row in batch.to_pylist():
                label = _read_label(row["parsed_data"])
                converted = convert_template_invoice(label) if {"header", "items", "summary"} <= set(label) else None
                if converted is None or label["header"]["invoice_no"] in numbers:
                    continue
                numbers.add(label["header"]["invoice_no"])
                reference, omitted = converted
                yield {"id": f"ti-{label['header']['invoice_no']}", "read_image": lambda row=row: row["image"]["bytes"],
                       "reference": reference, "omitted_fields": omitted, "country": None, "split": "train",
                       "seller": reference["issuer"]["tax_id"], "layout": "ti:template"}
