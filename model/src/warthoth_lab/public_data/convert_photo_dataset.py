"""Conversion of a photographed dataset kept in its original ZIP files."""

import json
from collections.abc import Iterator
from itertools import islice
from pathlib import Path
from zipfile import ZipFile

from .convert_portuguese_label import convert_portuguese_label
from .convert_receiptbench_label import convert_receiptbench_label
from .list_argentine_invoices import list_argentine_invoices
from .list_brazilian_receipts import list_brazilian_receipts
from .list_fatura_invoices import list_fatura_invoices
from .list_fatura_missing_templates import list_fatura_missing_templates
from .list_idsem_invoices import list_idsem_invoices
from .list_katanaml_invoices import list_katanaml_invoices
from .list_parquet_receipts import list_parquet_receipts
from .list_sroie_receipts import list_sroie_receipts
from .list_template_invoices import list_template_invoices
from .list_web_images import list_web_images
from .list_wildreceipts import list_wildreceipts
from .write_photo_manifest import write_photo_manifest

PHOTO_DATASETS = ("receiptbench", "invoices-receipts-pt", "receipts-ocr", "parquet-receipts", "fatura", "web-images",
                  "facturas-argentinas", "wildreceipt", "idsem", "fatura-missing", "katanaml", "sroie",
                  "notas-fiscais")


def _map_members(archive: ZipFile) -> dict[str, str]:
    """Map the base name of every file to its member, without the macOS copies."""
    members = [name for name in archive.namelist() if not name.endswith("/") and not name.startswith("__MACOSX")]
    return {Path(name).stem: name for name in members if not Path(name).name.startswith(".")}


def _list_receiptbench(source: Path) -> Iterator[dict]:
    """List the purchases of ReceiptBench."""
    with ZipFile(source / "ReceiptBench_json_v1.zip") as labels, ZipFile(source / "ReceiptBench_image_v1.zip") as photos:
        images = _map_members(photos)
        for key, member in sorted(_map_members(labels).items()):
            converted = convert_receiptbench_label(json.loads(labels.read(member).decode("utf-8-sig")))
            if converted is None or key not in images:
                continue
            reference, omitted, country = converted
            yield {"id": f"rb-{key}", "read_image": lambda name=images[key]: photos.read(name), "reference": reference,
                   "omitted_fields": omitted, "country": country, "seller": reference["issuer"]["name"],
                   "layout": f"rb:{key.rsplit('_', 1)[0]}"}


def _list_portuguese(source: Path) -> Iterator[dict]:
    """List the Portuguese documents; the personal collection is only for the test."""
    rows = []
    for record, collection in (("7213544", "personal"), ("6371710", "company")):
        with ZipFile(source / record / "2_Annotations_Json.zip") as labels:
            for key, member in sorted(_map_members(labels).items()):
                label = json.loads(labels.read(member).decode("utf-8-sig"))
                rows.append((record, collection, key, label["nif_seller"].strip() or label["company"].strip(), label))
    test_sellers = {seller for _, collection, _, seller, _ in rows if collection == "personal"}
    for record, collection, key, seller, label in rows:
        converted = convert_portuguese_label(label)
        if converted is None:
            continue
        # A seller of the test never appears in training.
        split = "test" if seller in test_sellers else "train"
        with ZipFile(source / record / "1_Images.zip") as photos:
            name = _map_members(photos).get(key)
            if name is None:
                continue
            yield {"id": f"pt-{collection}-{key}", "read_image": lambda name=name: photos.read(name),
                   "reference": converted[0], "omitted_fields": converted[1], "country": "PT", "seller": seller,
                   "split": split, "layout": f"pt:{collection}"}


def convert_photo_dataset(name: str, source: Path, output: Path, limit: int | None = None) -> dict[str, int]:
    """Convert one dataset and count its documents per split."""
    list_documents = {"receiptbench": _list_receiptbench, "invoices-receipts-pt": _list_portuguese,
                      "receipts-ocr": list_template_invoices, "parquet-receipts": list_parquet_receipts,
                      "fatura": list_fatura_invoices, "web-images": list_web_images,
                      "facturas-argentinas": list_argentine_invoices, "wildreceipt": list_wildreceipts,
                      "idsem": list_idsem_invoices, "fatura-missing": list_fatura_missing_templates,
                      "katanaml": list_katanaml_invoices, "sroie": list_sroie_receipts,
                      "notas-fiscais": list_brazilian_receipts}[name]
    return write_photo_manifest(islice(list_documents(source), limit), output)
