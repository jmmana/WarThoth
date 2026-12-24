"""Listing of the scanned receipts of the SROIE training file."""

import hashlib
import re
from collections.abc import Iterator
from pathlib import Path

from .convert_sroie_entities import convert_sroie_entities

_VALIDATION_SHARE = 8


def list_sroie_receipts(source: Path) -> Iterator[dict]:
    """List the usable receipts; the test file of the source is never read."""
    import pyarrow.parquet

    for path in sorted(source.rglob("train-*.parquet")):
        table = pyarrow.parquet.ParquetFile(path)
        for batch in table.iter_batches(batch_size=50, columns=["image", "key", "entities", "words"]):
            for row in batch.to_pylist():
                converted = convert_sroie_entities(row["entities"], row["words"])
                if converted is None:
                    continue
                # Receipts of one company stay together, whatever its spacing or punctuation.
                company = re.sub(r"[^0-9A-Z]", "", converted[0]["issuer"]["name"].upper())
                share = int(hashlib.sha256(company.encode()).hexdigest(), 16) % 100
                yield {"id": f"sroie-{row['key']}", "reference": converted[0], "omitted_fields": converted[1],
                       "read_image": lambda row=row: row["image"]["bytes"], "country": "MY", "seller": company,
                       "split": "validation" if share < _VALIDATION_SHARE else "train", "layout": f"sroie:{company}"}
