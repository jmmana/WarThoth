"""Images and manifest of a set of fictional documents."""

import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from .build_document import build_document
from .render_page_images import render_page_images
from .select_degradation import select_degradation
from .apply_degradation import apply_degradation

PIXEL_SCALE = 1.5


def generate_dataset(count: int, seed: int, output: Path, variants: int = 1,
                     has_countries: bool = False, has_hard_cases: bool = False,
                     has_contrast_cases: bool = False) -> int:
    """Write count documents and their manifest to output; return the number of records."""
    images_folder = output / "images"
    images_folder.mkdir(parents=True, exist_ok=True)
    records = 0
    with sync_playwright() as playwright, (output / "manifest.jsonl").open("w", encoding="utf-8") as manifest:
        browser = playwright.chromium.launch()
        page = browser.new_page(device_scale_factor=PIXEL_SCALE)
        for index in range(count):
            document = build_document(seed, index, has_countries, has_hard_cases, has_contrast_cases)
            sheets = render_page_images(page, document["html"], document["layout"], PIXEL_SCALE)
            for variant in range(variants):
                identifier = f"{document['id']}-v{variant}"
                degradation = select_degradation(f"{document['seed']}:{variant}")
                paths = []
                for number, sheet in enumerate(sheets, 1):
                    suffix = "png" if degradation["name"] == "clean" else "jpg"
                    path = f"images/{identifier}-p{number}.{suffix}"
                    damaged = apply_degradation(sheet, degradation["name"], degradation["strength"],
                                            f"{degradation['seed']}:{number}")
                    damaged.save(output / path, quality=92)
                    paths.append(path)
                record = {
                    "id": identifier, "images": paths, "reference": document["label"], "split": document["split"],
                    "layout": document["layout"]["id"], "degradation": degradation, "seed": seed,
                    "groups": {**document["groups"], "document": document["id"]},
                    **{name: document[name] for name in ("country", "country_values", "tax_name", "contrast")
                       if name in document},
                }
                manifest.write(json.dumps(record, ensure_ascii=False) + "\n")
                records += 1
        browser.close()
    return records
