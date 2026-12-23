"""Listing of the real invoice images gathered from public projects."""

import csv
import datetime
import hashlib
from collections.abc import Iterator
from pathlib import Path

from .build_unlabelled_document import build_unlabelled_document

_HANDWRITTEN = "BO1"
# All its pages come from one book of one pharmacy, so a few are enough.
_HANDWRITTEN_LIMIT = 40
_TEST_SHARE = 25


def _load_rows(path: Path) -> list[dict]:
    """Load a CSV table."""
    with path.open(encoding="utf-8-sig", newline="") as table:
        return list(csv.DictReader(table))


def _choose_split(group: str) -> str:
    """Reserve a quarter of the groups for the test, always the same ones."""
    return "test" if int(hashlib.sha256(group.encode()).hexdigest(), 16) % 100 < _TEST_SHARE else "train"


def _read_handwritten_values(label: dict) -> dict[str, str]:
    """Read the number, date and total; the customer of the tax record often differs from the paper."""
    date = datetime.datetime.strptime(label["fecha"], "%d/%m/%Y").date().isoformat()
    return {"header.number": label["num_factura"].zfill(6), "header.issue_date": date,
            "totals.grand_total": label["monto_total"].replace(",", ".")}


def _select_handwritten(folder: Path) -> dict[str, dict]:
    """Choose one well labelled photo of some invoices, in a fixed mixed order."""
    # A total of zero in the tax record is a cancelled invoice, whatever the paper says.
    labels = [row for row in _load_rows(folder / "etiquetas-annotations.csv")
              if row["num_factura"].isdigit() and row["fecha"] and row["monto_total"].strip("0,")]
    labels.sort(key=lambda row: hashlib.sha256(row["image_filename"].encode()).hexdigest())
    chosen: dict[str, dict] = {}
    for row in labels:
        chosen.setdefault(row["num_factura"], row)
    return {row["image_filename"]: row for row in list(chosen.values())[:_HANDWRITTEN_LIMIT]}


def list_web_images(source: Path) -> Iterator[dict]:
    """List the linked and the included images; what nobody annotated is left for the teachers."""
    handwritten = _select_handwritten(source / "enlazadas" / _HANDWRITTEN)
    for row in _load_rows(source / "enlaces_imagenes.csv"):
        origin, name = row["fuente"], Path(row["archivo"]).name
        if origin == _HANDWRITTEN and name not in handwritten:
            continue
        values = _read_handwritten_values(handwritten[name]) if origin == _HANDWRITTEN else {}
        # Photos of one shop stay together; a single shop never tells how new shops are read.
        group = _HANDWRITTEN if origin == _HANDWRITTEN else row["grupo_sugerido"] or f"{origin}-{Path(name).stem}"
        yield _build_document(f"web-{origin}-{Path(name).stem}", source / "enlazadas" / origin / name, values,
                              row["pais"], group, "train" if origin == _HANDWRITTEN else _choose_split(group))
    for row in _load_rows(source / "inventario.csv"):
        path = source / "incluidas" / row["archivo"]
        # The scans of one shop share the first part of their original file name.
        shop = Path(row["url_origen"]).stem.split("_")[0] if row["fuente"] == "JW" else path.stem
        yield _build_document(f"web-{path.stem}", path, {}, row["pais_fuente"], shop, _choose_split(shop))


def _build_document(key: str, path: Path, values: dict[str, str], country: str, group: str, split: str) -> dict:
    """Build the entry of one image."""
    reference, omitted = build_unlabelled_document(values)
    return {"id": key, "read_image": path.read_bytes, "reference": reference, "omitted_fields": omitted,
            "country": country if len(country) == 2 else None, "seller": group, "split": split, "layout": f"web:{group}"}
