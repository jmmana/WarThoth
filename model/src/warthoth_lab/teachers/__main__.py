"""Command line entry point of the teacher labels."""

import argparse
import json
from collections import Counter
from pathlib import Path

from .build_teacher_consensus import build_teacher_consensus
from .complete_training_row import complete_training_row
from .load_teacher_answers import load_teacher_answers
from .measure_teacher_accuracy import measure_teacher_accuracy
from .select_teacher_sample import select_teacher_sample


def _load_rows(path: Path) -> list[dict]:
    """Load the rows of a JSON Lines file."""
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _write_rows(path: Path, rows: list[dict]) -> None:
    """Write rows as JSON Lines."""
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


def _load_readings(folder: Path, name: str) -> dict[str, str]:
    """Load the transcriptions of the reader, without the cut ones."""
    return {row["id"]: row["output"] for path in sorted(folder.glob(f"{name}-read-*.jsonl"))
            for row in _load_rows(path) if row["output"] and not row.get("is_cut")}


def run_teacher_command() -> None:
    """Dispatch the sample and combine commands."""
    parser = argparse.ArgumentParser(prog="python -m warthoth_lab.teachers")
    commands = parser.add_subparsers(dest="command", required=True)
    sample = commands.add_parser("sample", help="choose training documents for the teachers")
    sample.add_argument("manifest", type=Path)
    sample.add_argument("output", type=Path)
    sample.add_argument("sizes", nargs="+", metavar="PREFIX=COUNT")
    combine = commands.add_parser("combine", help="measure the teachers and complete the annotations")
    combine.add_argument("manifest", type=Path)
    combine.add_argument("answers", type=Path, help="folder with the raw answers")
    combine.add_argument("output", type=Path, help="folder for the completed manifest and the report")
    combine.add_argument("--teachers", nargs=2, default=("nuextract3", "xiaomi-ocr-0"))
    combine.add_argument("--reader", default="paddleocr-vl-1.8")
    options = parser.parse_args()
    rows = _load_rows(options.manifest)
    if options.command == "sample":
        sizes = {name: int(count) for name, count in (item.split("=") for item in options.sizes)}
        _write_rows(options.output, select_teacher_sample(rows, sizes))
        return
    proposals = {name: load_teacher_answers(options.answers, name) for name in options.teachers}
    first, second = proposals.values()
    readings = _load_readings(options.answers, options.reader)
    consensus = {name: build_teacher_consensus(first[name], second[name], readings[name])
                 for name in first.keys() & second.keys() & readings.keys()}
    completed = [complete_training_row(row, consensus[row["id"]]) for row in rows if row["id"] in consensus]
    options.output.mkdir(parents=True, exist_ok=True)
    _write_rows(options.output / "completed.jsonl", completed)
    report = {"documents": {**{name: len(documents) for name, documents in proposals.items()},
                            "readings": len(readings), "compared": len(consensus)},
              "accuracy": measure_teacher_accuracy(rows, proposals, consensus),
              "added_fields": dict(Counter(unit for row in completed for unit in row["teacher_fields"]))}
    (options.output / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(report["documents"]))


if __name__ == "__main__":
    run_teacher_command()
