"""Command line entry point of the training."""

import argparse
from pathlib import Path

from ..inference.list_model_settings import list_model_settings
from .train_invoice_adapter import train_invoice_adapter


def run_training_command() -> None:
    """Parse the options and train."""
    parser = argparse.ArgumentParser(prog="python -m warthoth_lab.training")
    parser.add_argument("model", choices=[name for name, settings in list_model_settings().items()
                                          if settings["extract_lead"]])
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--epochs", type=int, default=2)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--longest-first", action="store_true", help="use the longest documents, to test memory")
    parser.add_argument("--standard", action="store_true", help="learn the standard invoice with its country")
    parser.add_argument("--rank", type=int, default=32)
    parser.add_argument("--learning-rate", type=float, default=1e-4)
    parser.add_argument("--accumulation", type=int, default=4, help="documents per GPU and step")
    parser.add_argument("--token-limit", type=int, default=16384)
    parser.add_argument("--time-limit", type=float, default=8 * 3600, help="seconds of training")
    parser.add_argument("--exam-size", type=int, default=24, help="validation documents of each exam; 0 for none")
    parser.add_argument("--exam-every", type=int, default=100, help="steps between exams")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--session-limit", type=float, default=None,
                        help="seconds before this session stops, to go on later with --resume")
    parser.add_argument("--resume", type=Path, default=None, help="output folder of the previous session")
    options = vars(parser.parse_args())
    train_invoice_adapter(options.pop("model"), options.pop("manifest"), options.pop("output"), options)


if __name__ == "__main__":
    run_training_command()
