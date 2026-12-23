"""Report of one folder run, as JSON and CSV."""

import csv
import io
import os
import tempfile
from collections import Counter
from pathlib import Path

from .write_result_file import write_result_file

_DECISIONS = ("accepted", "needs_review", "failed", "skipped", "duplicate")
_COLUMNS = ("file", "decision", "duplicate_of", "failure_code", "attempts", "result", "moved_to")


def _protect_cell(value: object) -> object:
    """Keep a spreadsheet from running a file name as a formula."""
    return f"'{value}" if isinstance(value, str) and value.startswith(("=", "+", "-", "@", "\t", "\r")) else value


def write_batch_report(target: Path, entries: list[dict]) -> dict:
    """Write batch-report.json and batch-report.csv and return the count of each decision."""
    found = Counter(entry["decision"] for entry in entries)
    counts = {decision: found[decision] for decision in _DECISIONS}
    write_result_file(target / "batch-report.json",
                      {"counts": counts, "files": [{name: entry[name] for name in _COLUMNS} for entry in entries]})
    text = io.StringIO()
    writer = csv.writer(text)
    writer.writerow(_COLUMNS)
    writer.writerows([_protect_cell(entry[name]) for name in _COLUMNS] for entry in entries)
    handle, temporary = tempfile.mkstemp(dir=target, prefix=".warthoth-", suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="") as stream:
            stream.write(text.getvalue())
        os.replace(temporary, target / "batch-report.csv")
    finally:
        Path(temporary).unlink(missing_ok=True)
    return counts
