"""Command line options shared by every command."""

import argparse
from decimal import Decimal, InvalidOperation
from pathlib import Path

from warthoth_lab.inference.list_model_settings import list_model_settings
from warthoth_lab.standard.parse_country_code import parse_country_code

from .input_limits import InputLimits


def _parse_tolerance(text: str) -> Decimal:
    """Parse a finite tolerance of zero or more."""
    try:
        value = Decimal(text)
    except InvalidOperation as error:
        raise argparse.ArgumentTypeError("not a number") from error
    if not value.is_finite() or value < 0:
        raise argparse.ArgumentTypeError("must be zero or more")
    return value


def _parse_country(text: str) -> str:
    """Parse a two-letter country code."""
    try:
        return parse_country_code(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error)) from error


def add_reader_arguments(parser: argparse.ArgumentParser) -> None:
    """Add the reader, tolerance and limit options; without a reader only XML can be read."""
    defaults = InputLimits()
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--model", choices=[name for name, base in list_model_settings().items()
                                            if base["extract_lead"]] + ["active"],
                        help="base model, or active for the one chosen with warthoth_engine.models")
    source.add_argument("--replay", type=Path, help="saved model answer, used instead of a model")
    parser.add_argument("--adapter", type=Path, help="LoRA adapter directory")
    parser.add_argument("--can-download", action="store_true", help="allow fetching the pinned base model")
    parser.add_argument("--replay-is-cut", action="store_true", help="treat the saved answer as cut")
    parser.add_argument("--tolerance", type=_parse_tolerance, default=Decimal(1))
    parser.add_argument("--country", type=_parse_country,
                        help="two-letter country of the invoices, such as CO; detected when omitted")
    for name in ("max_bytes", "max_pages", "max_pixels", "pdf_dpi", "max_lines"):
        parser.add_argument(f"--{name.replace('_', '-')}", type=int, default=getattr(defaults, name))
