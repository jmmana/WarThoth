"""Listing of the FATURA templates that print no date or no total, so the first listing has none of them."""

import json
import re
from collections.abc import Iterator
from pathlib import Path
from zipfile import ZipFile

from .choose_fatura_split import choose_fatura_split
from .convert_fatura_label import convert_fatura_label

_ROOT = "invoices_dataset_final"
_PER_TEMPLATE = 20


def list_fatura_missing_templates(source: Path) -> Iterator[dict]:
    """List some invoices of every template whose first instance lacks a date or a total."""
    with ZipFile(source / "FATURA2.zip") as archive:
        names = [re.fullmatch(rf"{_ROOT}/Annotations/Original_Format/(Template([0-9]+)_Instance([0-9]+))\.json", name)
                 for name in archive.namelist()]
        counts: dict[int, int] = {}
        missing: dict[int, bool] = {}
        for match in sorted(filter(None, names), key=lambda item: (int(item[2]), int(item[3]))):
            template = int(match[2])
            if counts.get(template, 0) == _PER_TEMPLATE or missing.get(template) is False:
                continue
            label = json.loads(archive.read(match[0]))
            if template not in missing:
                missing[template] = convert_fatura_label(label) is None
                if not missing[template]:
                    continue
            converted = convert_fatura_label(label, is_header_enough=True)
            if converted is None:
                continue
            counts[template] = counts.get(template, 0) + 1
            folder = "images" if counts[template] % 2 else "colored_images"
            yield {"id": f"fatura-{match[1]}", "reference": converted[0], "omitted_fields": converted[1],
                   "read_image": lambda name=f"{_ROOT}/{folder}/{match[1]}.jpg": archive.read(name),
                   "country": None, "seller": converted[0]["issuer"]["name"] or f"fatura-{template}",
                   "split": choose_fatura_split(template), "layout": f"fatura:{template}"}
