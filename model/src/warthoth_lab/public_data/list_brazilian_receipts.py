"""Listing of the Brazilian receipts of the notas-fiscais dataset."""

import json
from collections.abc import Iterator
from pathlib import Path
from zipfile import ZipFile

from .convert_brazilian_label import convert_brazilian_label


def list_brazilian_receipts(source: Path) -> Iterator[dict]:
    """List the usable receipts; there are too few of them to reserve any for validation."""
    with ZipFile(source / "images.zip") as photos:
        for line in (source / "train.jsonl").read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            converted = convert_brazilian_label(row["tokens"], row["labels"])
            if converted is None:
                continue
            key = Path(row["imagePath"]).stem
            yield {"id": f"nf-{key}", "reference": converted[0], "omitted_fields": converted[1],
                   "read_image": lambda name=row["imagePath"]: photos.read(name), "country": "BR", "split": "train",
                   "seller": converted[0]["issuer"]["tax_id"] or f"nf-{key}", "layout": "nf:receipt"}
