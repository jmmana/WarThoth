"""Command that processes a folder of invoices."""

import argparse
import json
import time
from pathlib import Path

from .add_reader_arguments import add_reader_arguments
from .build_digest_index import build_digest_index
from .build_reader_from_options import build_reader_from_options
from .extract_folder_file import extract_folder_file
from .list_input_files import list_input_files
from .list_stable_files import list_stable_files
from .move_file_safely import move_file_safely
from .project_profile import PROFILES, project_profile
from .write_batch_report import write_batch_report
from .write_result_file import write_result_file

_MAXIMUM_WAIT_ROUNDS = 30


def _build_parser() -> argparse.ArgumentParser:
    """Build the options of the folder command."""
    parser = argparse.ArgumentParser(prog="warthoth_engine folder",
                                     description="Extract every invoice of a folder. Contents are never changed.")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path, help="one JSON per input file, keeping subfolders, and a batch report")
    parser.add_argument("--processed", type=Path, help="move accepted and needs_review originals here")
    parser.add_argument("--errors", type=Path, help="move failed originals here")
    parser.add_argument("--profile", choices=PROFILES, help="also write NAME.PROFILE.json for each result")
    parser.add_argument("--maximum-attempts", type=int, default=2,
                        help="tries per run when the model or the machine fails")
    parser.add_argument("--watch", action="store_true", help="keep watching until interrupted")
    parser.add_argument("--settle-seconds", type=float, default=2.0,
                        help="how long a file must stay unchanged before it is read")
    add_reader_arguments(parser)
    return parser


def _process_file(path: Path, source: Path, target: Path, options: argparse.Namespace, reader, limits,
                  index: dict) -> dict:
    """Extract one file, write its view and move the original as asked."""
    name = path.relative_to(source)
    before = path.stat()
    entry = extract_folder_file(path, target, name.as_posix(), reader, options.tolerance, limits, index,
                                options.maximum_attempts, bool(options.processed or options.errors))
    if options.profile and entry["result"]:
        output = target / entry["result"]
        view = project_profile(json.loads(output.read_bytes()), options.profile)
        write_result_file(output.with_name(f"{output.stem}.{options.profile}.json"), view)
    decision = entry["result_decision"]
    folder = options.errors if decision == "failed" else options.processed
    # Without a model the file was never tried, so it waits in the input.
    if folder and entry["failure_code"] != "no_reader":
        after = path.stat()
        if (before.st_size, before.st_mtime_ns) == (after.st_size, after.st_mtime_ns):
            entry["moved_to"] = str(move_file_safely(path, folder.resolve() / name))
    return entry


def run_folder_command(arguments: list[str]) -> int:
    """Process a folder once or keep watching it; exit 1 with failures, 3 with reviews, else 0."""
    parser = _build_parser()
    options = parser.parse_args(arguments)
    source, target = options.input.resolve(), options.output.resolve()
    if not source.is_dir():
        parser.error("INPUT must be a folder")
    folders = [folder.resolve() for folder in (source, target, options.processed, options.errors) if folder]
    # Nesting either way could let a result land on an original, or a moved file be read again.
    for number, first in enumerate(folders):
        if any(first == other or first in other.parents or other in first.parents for other in folders[number + 1:]):
            parser.error("INPUT, OUTPUT, --processed and --errors must be separate folders, none inside another")
    if not options.settle_seconds >= 0:
        parser.error("--settle-seconds must be zero or more")
    if options.maximum_attempts < 1:
        parser.error("--maximum-attempts must be one or more")
    reader, limits = build_reader_from_options(parser, options)
    target.mkdir(parents=True, exist_ok=True)
    index = build_digest_index(target)
    entries, seen, rounds = [], {}, 0
    counts = write_batch_report(target, entries)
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
                    entry = _process_file(path, source, target, options, reader, limits, index)
                    if entry["moved_to"]:
                        del seen[path]
                except Exception as error:  # One bad file never stops the batch.
                    entry = {"file": name.as_posix(), "decision": "failed", "duplicate_of": None,
                             "failure_code": type(error).__name__, "attempts": 0, "result": None, "moved_to": None}
                    print(f"error {type(error).__name__}: {name}", flush=True)
                entries.append(entry)
                if entry["decision"] != "skipped":
                    print(f"{entry['decision']} {name}", flush=True)
            if stable:
                counts = write_batch_report(target, entries)
            if options.watch:
                time.sleep(1)
                continue
            rounds += 1
            if not changing or rounds >= _MAXIMUM_WAIT_ROUNDS:
                for path in changing:
                    name = path.relative_to(source)
                    entries.append({"file": name.as_posix(), "decision": "failed", "duplicate_of": None,
                                    "failure_code": "still_changing", "attempts": 0, "result": None,
                                    "moved_to": None})
                    print(f"failed (still changing) {name}", flush=True)
                counts = write_batch_report(target, entries)
                break
    except KeyboardInterrupt:
        counts = write_batch_report(target, entries)
    print(", ".join(f"{name}: {count}" for name, count in counts.items()))
    return 1 if counts["failed"] else 3 if counts["needs_review"] else 0
