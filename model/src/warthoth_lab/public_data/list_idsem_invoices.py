"""Listing of the IDSEM electricity bills of the labelled templates."""

import json
import re
from collections.abc import Iterator
from pathlib import Path

from .convert_idsem_label import convert_idsem_label
from .list_wrapped_zip_members import list_wrapped_zip_members
from .read_pdf_page_texts import read_pdf_page_texts
from .read_wrapped_zip_member import read_wrapped_zip_member
from .render_pdf_page import render_pdf_page

# Its layout is like no other one, so it shows how an unseen layout is read.
_VALIDATION_TEMPLATE = 5
_TRAIN_PER_TEMPLATE = 100
_VALIDATION_DOCUMENTS = 30


def list_idsem_invoices(source: Path) -> Iterator[dict]:
    """List the first usable bills of every template of the training folder; the test folder has no labels."""
    path = source / "idsem.zip"
    members = list_wrapped_zip_members(path)
    labels = [re.fullmatch(r"idsem/training/template(\d+)/(Invoice\d+)\.json", name) for name in members]
    counts: dict[int, int] = {}
    with path.open("rb") as archive:
        for match in sorted(filter(None, labels), key=lambda item: (int(item[1]), item[2])):
            template = int(match[1])
            is_validation = template == _VALIDATION_TEMPLATE
            if counts.get(template, 0) == (_VALIDATION_DOCUMENTS if is_validation else _TRAIN_PER_TEMPLATE):
                continue
            name = match[0].removesuffix(".json") + ".pdf"
            if name not in members:
                continue
            label = json.loads(read_wrapped_zip_member(archive, match[0], members[match[0]]).decode("utf-8-sig"))
            data = read_wrapped_zip_member(archive, name, members[name])
            converted = convert_idsem_label(label, read_pdf_page_texts(data))
            if converted is None:
                continue
            reference, omitted, pages = converted
            counts[template] = counts.get(template, 0) + 1
            yield {"id": f"idsem-{template}-{match[2]}", "reference": reference, "omitted_fields": omitted,
                   "read_pages": lambda data=data, pages=pages: [render_pdf_page(data, page) for page in pages],
                   "country": "ES", "seller": reference["issuer"]["name"], "layout": f"idsem:{template}",
                   "split": "validation" if is_validation else "train"}
