"""Command line of the Engine."""

import argparse
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path

from warthoth_lab.inference.list_model_settings import list_model_settings

from .engine_error import EngineError
from .extract_invoice import extract_invoice
from .input_limits import InputLimits
from .replay_reader import ReplayReader
from .transformers_reader import TransformersReader

_EXIT_CODES = {"accepted": 0, "failed": 1, "needs_review": 3}


def _parse_tolerance(text: str) -> Decimal:
    """Parse a finite tolerance of zero or more."""
    try:
        value = Decimal(text)
    except InvalidOperation as error:
        raise argparse.ArgumentTypeError("not a number") from error
    if not value.is_finite() or value < 0:
        raise argparse.ArgumentTypeError("must be zero or more")
    return value


def _build_parser() -> argparse.ArgumentParser:
    """Build the argument parser."""
    defaults = InputLimits()
    parser = argparse.ArgumentParser(prog="warthoth_engine", description="Extract and verify one invoice locally.")
    parser.add_argument("file", type=Path, help="PNG, JPEG or PDF invoice")
    parser.add_argument("--output", type=Path, required=True, help="result JSON file")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--model", choices=[name for name, base in list_model_settings().items()
                                            if base["extract_lead"]])
    source.add_argument("--replay", type=Path, help="saved model answer, used instead of a model")
    parser.add_argument("--adapter", type=Path, help="LoRA adapter directory")
    parser.add_argument("--can-download", action="store_true", help="allow fetching the pinned base model")
    parser.add_argument("--replay-is-cut", action="store_true", help="treat the saved answer as cut")
    parser.add_argument("--tolerance", type=_parse_tolerance, default=Decimal(1))
    for name in ("max_bytes", "max_pages", "max_pixels", "pdf_dpi"):
        parser.add_argument(f"--{name.replace('_', '-')}", type=int, default=getattr(defaults, name))
    return parser


def run_engine_command(arguments: list[str] | None = None) -> int:
    """Run one extraction and write its result; exit 0 accepted, 3 needs review, 1 failed."""
    parser = _build_parser()
    options = parser.parse_args(arguments)
    if options.output.resolve() == options.file.resolve():
        parser.error("--output must not overwrite the input file")
    if options.adapter and not options.model:
        parser.error("--adapter needs --model")
    try:
        if options.replay:
            reader = ReplayReader(options.replay.read_text(encoding="utf-8"), options.replay_is_cut)
        else:
            reader = TransformersReader(options.model, options.adapter, options.can_download)
    except (OSError, UnicodeError) as error:
        parser.error(f"cannot read the saved answer: {type(error).__name__}")
    except EngineError as error:
        parser.error(error.message)
    limits = InputLimits(options.max_bytes, options.max_pages, options.max_pixels, options.pdf_dpi)
    result = extract_invoice(options.file, reader, options.tolerance, limits)
    options.output.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(result["decision"])
    return _EXIT_CODES[result["decision"]]
