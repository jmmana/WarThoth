"""Writing of photographed documents and their manifest."""

import hashlib
import io
import json
from collections import Counter
from collections.abc import Iterable
from pathlib import Path

_MAXIMUM_SIDE = 2200


def _choose_split(seller: str) -> str:
    """Keep every document of one seller in the same split: 90 % train, 5 % validation, 5 % test."""
    share = int(hashlib.sha256(seller.casefold().encode()).hexdigest(), 16) % 100
    return "train" if share < 90 else "validation" if share < 95 else "test"


def write_photo_manifest(documents: Iterable[dict], output: Path) -> dict[str, int]:
    """Write the images and one manifest row per document; unreadable or repeated images are left out."""
    from PIL import Image, ImageOps

    counts, seen, uses = {}, set(), Counter()
    (output / "images").mkdir(parents=True, exist_ok=True)
    with (output / "manifest.jsonl").open("w", encoding="utf-8") as manifest:
        for document in documents:
            # A document of several pages gives all of them at once.
            pages = document["read_pages"]() if "read_pages" in document else [document["read_image"]()]
            digest = hashlib.sha256(b"".join(pages)).hexdigest()
            try:
                images = [ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB") for data in pages]
            except (OSError, ValueError, Image.DecompressionBombError):
                images = []
            reason = "repeated" if digest in seen else "unreadable" if not images else None
            if reason:
                counts[reason] = counts.get(reason, 0) + 1
                continue
            seen.add(digest)
            # Two source files may share a name, and the second image would replace the first one.
            uses[document["id"]] += 1
            key = document["id"] + (f"-{uses[document['id']]}" if uses[document["id"]] > 1 else "")
            split = document.get("split") or _choose_split(document["seller"])
            names = [f"images/{key}-p{number}.jpg" for number in range(1, len(images) + 1)]
            for image, name in zip(images, names):
                image.thumbnail((_MAXIMUM_SIDE, _MAXIMUM_SIDE))
                image.save(output / name, quality=90)
            manifest.write(json.dumps({
                "id": key, "images": names, "reference": document["reference"],
                "omitted_fields": document["omitted_fields"], "country": document["country"], "split": split,
                **({"tax_name": document["tax_name"]} if document.get("tax_name") else {}),
                "layout": document["layout"], "groups": {"document": key, "issuer": document["seller"]},
            }, ensure_ascii=False) + "\n")
            counts[split] = counts.get(split, 0) + 1
    return counts
