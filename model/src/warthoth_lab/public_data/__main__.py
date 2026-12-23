"""Command line entry point of the public dataset conversion."""

import argparse
import json
from pathlib import Path

from .convert_spanish_dataset import convert_spanish_dataset


def run_conversion_command() -> None:
    """Parse the options and convert one parquet file."""
    parser = argparse.ArgumentParser(prog="python -m warthoth_lab.public_data")
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--split", choices=("train", "validation"), required=True)
    parser.add_argument("--family-split", choices=("train", "heldout"), required=True,
                        help="group of templates of the dataset, to keep validation templates out of training")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--seed", type=int, default=7)
    options = parser.parse_args()
    print(json.dumps(convert_spanish_dataset(options.source, options.output, options.split, options.family_split,
                                             options.limit, options.seed)))


if __name__ == "__main__":
    run_conversion_command()
