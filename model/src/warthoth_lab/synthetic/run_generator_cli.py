"""Command line of the generator."""

import argparse
import time
from pathlib import Path

from .generate_dataset import generate_dataset


def run_generator_cli(arguments: list[str] | None = None) -> None:
    """Parse the command line, refuse outputs inside a repository and generate."""
    parser = argparse.ArgumentParser(prog="python -m warthoth_lab.synthetic", description=__doc__)
    parser.add_argument("--count", type=int, default=100)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--variants", type=int, default=1, help="degraded variants per document")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--countries", action="store_true", help="mix invoices of several countries")
    parser.add_argument("--hard-cases", action="store_true",
                        help="add coded units, long tables and pages without products")
    parser.add_argument("--contrast-cases", action="store_true",
                        help="add authorities, software makers, withholdings and new layouts; no test documents")
    options = parser.parse_args(arguments)
    output = options.output.resolve()
    if any((folder / ".git").exists() for folder in (output, *output.parents)):
        parser.error("--output must be outside any git repository")
    started = time.perf_counter()
    records = generate_dataset(options.count, options.seed, output, options.variants, options.countries,
                               options.hard_cases, options.contrast_cases)
    elapsed = time.perf_counter() - started
    print(f"{records} records in {output} ({elapsed:.1f} s, {options.count / elapsed:.2f} documents/s)")
