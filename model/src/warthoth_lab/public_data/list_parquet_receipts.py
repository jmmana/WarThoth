"""Receipts of the public datasets kept in parquet files."""

import json
from collections.abc import Iterator
from pathlib import Path

from .convert_cord_label import convert_cord_label
from .convert_receipt_fields import convert_receipt_fields


def list_parquet_receipts(source: Path) -> Iterator[dict]:
    """List the receipts of one CORD or synthetic receipts file, told apart by its columns."""
    import pyarrow.parquet

    table = pyarrow.parquet.ParquetFile(source)
    is_cord = "ground_truth" in table.schema_arrow.names
    columns = ["image", "ground_truth"] if is_cord else ["id", "image_photo", "fields"]
    position = 0
    for batch in table.iter_batches(batch_size=50, columns=columns):
        for row in batch.to_pylist():
            position += 1
            if is_cord:
                converted = convert_cord_label(json.loads(row["ground_truth"])["gt_parse"])
                key = f"cord-{source.stem}-{position:04d}"
                details = {"country": "ID", "seller": key, "layout": "cord",
                           "split": "test" if "test" in source.stem else "train"}
            else:
                fields = row["fields"] if isinstance(row["fields"], dict) else json.loads(row["fields"])
                converted, key = convert_receipt_fields(fields), f"sr-{row['id']}"
                details = {"seller": fields["merchant"], "layout": f"sr:{fields['locale']}"}
                if converted:
                    details |= {"country": converted[2], "tax_name": converted[3]}
            if converted:
                image = row["image" if is_cord else "image_photo"]["bytes"]
                yield {"id": key, "read_image": lambda image=image: image, "reference": converted[0],
                       "omitted_fields": converted[1], **details}
