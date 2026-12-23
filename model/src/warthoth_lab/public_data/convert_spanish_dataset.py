"""Conversion of a parquet file of invoices-es-synthetic into a WarThoth manifest."""

import json
import random
from collections import Counter
from pathlib import Path

from .convert_spanish_invoice import convert_spanish_invoice


def convert_spanish_dataset(source: Path, output: Path, split: str, family_split: str, limit: int | None = None,
                            seed: int = 7) -> dict:
    """Write images and a manifest with the documents of one group of templates, and count what was left out."""
    import io

    import pyarrow.parquet as parquet
    from PIL import Image

    (output / "images").mkdir(parents=True, exist_ok=True)
    table = parquet.ParquetFile(source)
    positions = list(range(table.metadata.num_rows))
    random.Random(seed).shuffle(positions)
    counts, first = Counter(), 0
    details = table.read(columns=["messages", "metadata"]).to_pylist()
    kept = {}
    for position in positions:
        if limit is not None and len(kept) >= limit:
            break
        metadata = json.loads(details[position]["metadata"])
        if metadata["family_split"] != family_split:
            counts["other templates"] += 1
            continue
        converted = convert_spanish_invoice(json.loads(details[position]["messages"][1]["content"][0]["text"]),
                                            metadata)
        if converted is None:
            counts["does not fit"] += 1
            continue
        kept[position] = (*converted, metadata)
    with (output / "manifest.jsonl").open("w", encoding="utf-8") as manifest:
        for batch in table.iter_batches(batch_size=64, columns=["id", "images"]):
            for offset, row in enumerate(batch.to_pylist()):
                if first + offset not in kept:
                    continue
                reference, omitted, metadata = kept[first + offset]
                identifier = f"es-{row['id']}"
                name = f"images/{identifier}-p1.jpg"
                Image.open(io.BytesIO(row["images"][0]["bytes"])).convert("RGB").save(output / name, quality=92)
                manifest.write(json.dumps({
                    "id": identifier, "images": [name], "reference": reference, "omitted_fields": omitted,
                    "split": split, "layout": f"es:{metadata['template_family']}",
                    "degradation": {"name": metadata["channel"]}, "seed": metadata["seed"]["sample"],
                    "groups": {"document": identifier, "issuer": reference["issuer"]["name"]},
                }, ensure_ascii=False) + "\n")
            first += batch.num_rows
    return {"kept": len(kept), **counts}
