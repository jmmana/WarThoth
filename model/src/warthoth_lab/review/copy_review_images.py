"""Copy of the invoice pages next to the review page."""

import shutil
from pathlib import Path


def copy_review_images(invoices: list[dict], source_folder: Path, output: Path) -> None:
    """Copy each page under a generated name and store the relative paths in the invoices."""
    (output / "images").mkdir(parents=True, exist_ok=True)
    for number, invoice in enumerate(invoices):
        copied = []
        for page, image in enumerate(invoice["images"], start=1):
            source = source_folder / image
            suffix = source.suffix.lower()
            if suffix not in (".jpg", ".jpeg", ".png", ".webp"):
                raise ValueError(f"manifest '{invoice['id']}': unsupported image type '{suffix}'")
            target = f"images/{number:05d}-p{page}{suffix}"
            shutil.copyfile(source, output / target)
            copied.append(target)
        invoice["pages"] = copied
