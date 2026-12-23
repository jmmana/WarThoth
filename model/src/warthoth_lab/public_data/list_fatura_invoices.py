"""Listing of the fictional FATURA invoices of 50 templates."""

import json
import re
from collections.abc import Iterator
from pathlib import Path
from zipfile import ZipFile

from .convert_fatura_label import convert_fatura_label

_ROOT = "invoices_dataset_final"
_PER_TEMPLATE = 25


def _choose_split(template: int) -> str:
    """Keep every invoice of one template in the same split: 40 train, 5 validation and 5 test templates."""
    return {0: "test", 5: "validation"}.get(template % 10, "train")


def list_fatura_invoices(source: Path) -> Iterator[dict]:
    """List some invoices of every template, half of them with a coloured background."""
    with ZipFile(source / "FATURA2.zip") as archive:
        names = [re.fullmatch(rf"{_ROOT}/Annotations/Original_Format/(Template([0-9]+)_Instance([0-9]+))\.json", name)
                 for name in archive.namelist()]
        counts: dict[int, int] = {}
        for match in sorted(filter(None, names), key=lambda item: (int(item[3]), int(item[2]))):
            template = int(match[2])
            if counts.get(template, 0) == _PER_TEMPLATE:
                continue
            converted = convert_fatura_label(json.loads(archive.read(match[0])))
            if converted is None:
                continue
            counts[template] = counts.get(template, 0) + 1
            folder = "images" if counts[template] % 2 else "colored_images"
            yield {"id": f"fatura-{match[1]}", "reference": converted[0], "omitted_fields": converted[1],
                   "read_image": lambda name=f"{_ROOT}/{folder}/{match[1]}.jpg": archive.read(name),
                   "country": None, "seller": converted[0]["issuer"]["name"] or f"fatura-{template}", "split": _choose_split(template),
                   "layout": f"fatura:{template}"}
