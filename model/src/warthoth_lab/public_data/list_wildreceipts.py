"""Photographed receipts of the WildReceipt dataset, kept in its original TAR file."""

import json
import tarfile
from collections.abc import Iterator
from pathlib import Path

from .convert_wildreceipt_label import convert_wildreceipt_label

_STORE_NAME = 1


def list_wildreceipts(source: Path) -> Iterator[dict]:
    """List every receipt with a clear total; the official test stays out of training."""
    with tarfile.open(source / "wildreceipt.tar") as archive:
        rows = [(name, json.loads(line)) for name in ("train", "test")
                for line in archive.extractfile(f"wildreceipt/{name}.txt").read().decode().splitlines() if line.strip()]
        test_stores = {item["text"].casefold() for name, row in rows if name == "test"
                       for item in row["annotations"] if item["label"] == _STORE_NAME}
        for name, row in rows:
            converted = convert_wildreceipt_label(row["annotations"])
            if converted is None:
                continue
            key = Path(row["file_name"]).stem
            store = next((item["text"] for item in row["annotations"] if item["label"] == _STORE_NAME), key)
            # A store of the test never appears in training.
            yield {"id": f"wr-{key}", "reference": converted[0], "omitted_fields": converted[1], "country": None,
                   "read_image": lambda row=row: archive.extractfile(f"wildreceipt/{row['file_name']}").read(),
                   "seller": store, "split": "test" if name == "test" or store.casefold() in test_stores else "train",
                   "layout": "wildreceipt"}
