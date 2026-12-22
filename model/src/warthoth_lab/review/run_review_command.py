"""Command line entry point of the review page."""

import argparse
import sys
from decimal import Decimal
from pathlib import Path

from ..evaluation.parse_decimal_value import parse_decimal_value
from .build_review_data import build_review_data
from .copy_review_images import copy_review_images
from .render_review_page import render_review_page


def run_review_command(arguments: list[str] | None = None) -> int:
    """Write index.html and the images, refusing outputs inside a repository; return 2 on input errors."""
    parser = argparse.ArgumentParser(prog="python -m warthoth_lab.review",
                                     description="Build a local page to review predictions invoice by invoice.")
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--predictions", action="append", required=True, metavar="NAME=FILE")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tolerance", default="1", help="absolute money tolerance for arithmetic, default 1")
    parser.add_argument("--fictional", action="store_true", help="state that the invoices are fictitious")
    options = parser.parse_args(arguments)
    tolerance = parse_decimal_value(options.tolerance)
    if tolerance is None or tolerance < Decimal(0):
        parser.error("--tolerance must be a non negative decimal such as 1")
    models: dict[str, Path] = {}
    for item in options.predictions:
        name, separator, file_name = item.partition("=")
        if not separator or not name.strip() or not file_name:
            parser.error(f"--predictions needs NAME=FILE, got '{item}'")
        if name in models:
            parser.error(f"--predictions repeats the name '{name}'")
        models[name] = Path(file_name)
    output = options.output.resolve()
    if any((folder / ".git").exists() for folder in (output, *output.parents)):
        parser.error("--output must be outside any git repository")
    try:
        data = build_review_data(options.manifest, models, tolerance)
        copy_review_images(data["invoices"], options.manifest.resolve().parent, output)
    except (OSError, ValueError) as error:
        print(f"Input error: {error}", file=sys.stderr)
        return 2
    page = output / "index.html"
    page.write_text(render_review_page(data, options.fictional), encoding="utf-8", errors="replace")
    print(f"{len(data['invoices'])} invoices, {len(models)} models: {page}")
    return 0
