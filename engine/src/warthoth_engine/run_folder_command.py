"""Command that processes a folder of invoices."""

import argparse
import time
from collections import Counter
from pathlib import Path

from .add_reader_arguments import add_reader_arguments
from .build_reader_from_options import build_reader_from_options
from .list_input_files import list_input_files
from .list_stable_files import list_stable_files
from .extract_folder_file import extract_folder_file

_MAXIMUM_WAIT_ROUNDS = 30


def run_folder_command(arguments: list[str]) -> int:
    """Process a folder once or keep watching it; exit 1 with failures, 3 with reviews, else 0."""
    parser = argparse.ArgumentParser(prog="warthoth_engine folder",
                                     description="Extract every invoice of a folder. Originals are only read.")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path, help="one JSON per input file, keeping subfolders")
    parser.add_argument("--watch", action="store_true", help="keep watching until interrupted")
    parser.add_argument("--settle-seconds", type=float, default=2.0,
                        help="how long a file must stay unchanged before it is read")
    add_reader_arguments(parser)
    options = parser.parse_args(arguments)
    source, target = options.input.resolve(), options.output.resolve()
    if not source.is_dir():
        parser.error("INPUT must be a folder")
    # Nesting either way could let a result land on an original.
    if source == target or source in target.parents or target in source.parents:
        parser.error("INPUT and OUTPUT must be separate folders, neither inside the other")
    if not options.settle_seconds >= 0:
        parser.error("--settle-seconds must be zero or more")
    reader, limits = build_reader_from_options(parser, options)
    target.mkdir(parents=True, exist_ok=True)
    counts, seen, rounds = Counter(), {}, 0
    try:
        while True:
            pending = []
            for path in list_input_files(source):
                try:
                    status = path.stat()
                except OSError:
                    continue
                if seen.get(path) != (status.st_size, status.st_mtime_ns):
                    pending.append(path)
            stable, changing = list_stable_files(pending, options.settle_seconds)
            for path in stable:
                name = path.relative_to(source)
                try:
                    status = path.stat()
                    seen[path] = status.st_size, status.st_mtime_ns
                    decision = extract_folder_file(path, target / f"{name}.json", reader,
                                                   options.tolerance, limits)
                except Exception as error:  # One bad file never stops the batch.
                    decision = "failed"
                    print(f"error {type(error).__name__}: {name}", flush=True)
                counts[decision] += 1
                if decision != "skipped":
                    print(f"{decision} {name}", flush=True)
            if options.watch:
                time.sleep(1)
                continue
            rounds += 1
            if not changing or rounds >= _MAXIMUM_WAIT_ROUNDS:
                for path in changing:
                    counts["failed"] += 1
                    print(f"failed (still changing) {path.relative_to(source)}", flush=True)
                break
    except KeyboardInterrupt:
        pass
    print(", ".join(f"{name}: {counts[name]}" for name in ("accepted", "needs_review", "failed", "skipped")))
    return 1 if counts["failed"] else 3 if counts["needs_review"] else 0
