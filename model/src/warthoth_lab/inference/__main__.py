"""Command line entry point of the inference tools."""

import argparse
import json
from collections import Counter
from pathlib import Path

from .build_contract_document import build_contract_document
from .compute_reading_recall import compute_reading_recall
from .list_model_settings import list_model_settings
from .parse_model_json import parse_model_json
from .rename_standard_answer import rename_standard_answer
from .run_model_predictions import run_model_predictions


def _load_rows(path: Path) -> list[dict]:
    """Load the rows of a JSON Lines file."""
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _normalize_predictions(source: Path, target: Path, has_contract_format: bool,
                           is_standard: bool = False) -> None:
    """Write contract documents from raw answers, keeping unreadable answers as they are."""
    with target.open("w", encoding="utf-8") as output:
        for row in _load_rows(source):
            answer = parse_model_json(row["output"] or "")
            if answer is not None:
                if is_standard:
                    row.update(country=answer.get("country"), country_fields=answer.get("country_fields"))
                    answer = rename_standard_answer(answer)
                row["output"] = build_contract_document(answer, has_contract_format)
            output.write(json.dumps(row, ensure_ascii=False) + "\n")


def _print_reading_recall(manifest: Path, predictions: Path) -> None:
    """Print the share of reference values found in the transcriptions."""
    references = {row["id"]: row["reference"] for row in _load_rows(manifest)}
    found, expected = Counter(), Counter()
    for row in _load_rows(predictions):
        for kind, (hits, total) in compute_reading_recall(references[row["id"]], row["output"] or "").items():
            found[kind] += hits
            expected[kind] += total
    for kind, total in expected.items():
        print(f"{kind}: {found[kind]}/{total}" + (f" = {found[kind] / total:.1%}" if total else ""))


def run_inference_command() -> None:
    """Dispatch the predict, normalize and recall commands."""
    parser = argparse.ArgumentParser(prog="python -m warthoth_lab.inference")
    commands = parser.add_subparsers(dest="command", required=True)
    predict = commands.add_parser("predict")
    predict.add_argument("model", choices=list(list_model_settings()))
    predict.add_argument("manifest", type=Path)
    predict.add_argument("output", type=Path)
    predict.add_argument("--limit", type=int, default=None)
    predict.add_argument("--split", choices=("train", "validation", "test"), default=None)
    predict.add_argument("--adapter", type=Path, default=None)
    predict.add_argument("--shard", type=int, nargs=2, default=(0, 1), metavar=("INDEX", "COUNT"))
    predict.add_argument("--tasks", nargs="+", choices=("read", "extract"), default=("read", "extract"))
    predict.add_argument("--standard", action="store_true", help="ask for the standard invoice with its country")
    predict.add_argument("--complete", action="store_true", help="ask for every field, annotated or not")
    predict.add_argument("--time-limit", type=float, default=None, help="seconds shared by all the tasks")
    normalize = commands.add_parser("normalize")
    normalize.add_argument("source", type=Path)
    normalize.add_argument("target", type=Path)
    normalize.add_argument("--trained", action="store_true", help="answers come from a model trained on the contract")
    normalize.add_argument("--standard", action="store_true", help="answers use the standard invoice format")
    recall = commands.add_parser("recall")
    recall.add_argument("manifest", type=Path)
    recall.add_argument("predictions", type=Path)
    options = parser.parse_args()
    if options.command == "predict":
        run_model_predictions(options.model, options.manifest, options.output, options.limit,
                              options.split, options.adapter, tuple(options.shard), tuple(options.tasks), options.standard,
                              options.complete, options.time_limit)
    elif options.command == "normalize":
        _normalize_predictions(options.source, options.target, options.trained or options.standard,
                               options.standard)
    else:
        _print_reading_recall(options.manifest, options.predictions)


if __name__ == "__main__":
    run_inference_command()
