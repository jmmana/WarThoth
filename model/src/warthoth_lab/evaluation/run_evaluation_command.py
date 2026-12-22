"""Command line entry point of the evaluator."""

import argparse
import json
import sys
from decimal import Decimal
from pathlib import Path

from .build_evaluation_report import build_evaluation_report
from .load_evaluation_cases import load_evaluation_cases
from .parse_decimal_value import parse_decimal_value


def run_evaluation_command(arguments: list[str] | None = None) -> int:
    """Run the evaluation and write the report; return 2 on input errors."""
    parser = argparse.ArgumentParser(prog="python -m warthoth_lab.evaluation")
    parser.add_argument("reference", type=Path)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tolerance", default="0", help="absolute money tolerance, default 0")
    options = parser.parse_args(arguments)
    tolerance = parse_decimal_value(options.tolerance)
    if tolerance is None or tolerance < Decimal(0):
        parser.error("--tolerance must be a non negative decimal such as 0.01")
    try:
        cases = load_evaluation_cases(options.reference, options.predictions)
    except (OSError, ValueError) as error:
        print(f"Input error: {error}", file=sys.stderr)
        return 2
    report = build_evaluation_report(cases, tolerance)
    options.output.write_text(json.dumps(report, indent=2, ensure_ascii=False, default=str) + "\n",
                              encoding="utf-8")
    summary = report["summary"]
    print(f"eligible={summary['eligible']} auto_accepted={summary['auto_accepted']} "
          f"needs_review={summary['needs_review']} technical_failure={summary['technical_failure']}")
    return 0
