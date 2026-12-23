"""Command line entry point of the public dataset conversion."""

import argparse
import json
from pathlib import Path

from .convert_photo_dataset import PHOTO_DATASETS, convert_photo_dataset
from .convert_spanish_dataset import convert_spanish_dataset


def run_conversion_command() -> None:
    """Parse the options and convert one dataset."""
    parser = argparse.ArgumentParser(prog="python -m warthoth_lab.public_data")
    parser.add_argument("source", type=Path, help="parquet file, or the folder of a photographed dataset")
    parser.add_argument("output", type=Path)
    parser.add_argument("--dataset", choices=("invoices-es-synthetic", *PHOTO_DATASETS), default="invoices-es-synthetic")
    parser.add_argument("--split", choices=("train", "validation"), help="only for invoices-es-synthetic")
    parser.add_argument("--family-split", choices=("train", "heldout"),
                        help="group of templates of the dataset, to keep validation templates out of training")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--seed", type=int, default=7)
    options = parser.parse_args()
    if options.dataset in PHOTO_DATASETS:
        counts = convert_photo_dataset(options.dataset, options.source, options.output, options.limit)
    elif options.split and options.family_split:
        counts = convert_spanish_dataset(options.source, options.output, options.split, options.family_split,
                                         options.limit, options.seed)
    else:
        parser.error("invoices-es-synthetic needs --split and --family-split")
    print(json.dumps(counts))


if __name__ == "__main__":
    run_conversion_command()
