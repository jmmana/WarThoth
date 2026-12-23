"""Command line: python -m warthoth_lab.progress OWNER/NOTEBOOK PAGE.html."""

import argparse
from pathlib import Path

from .follow_kaggle_training import follow_kaggle_training


def run_progress_command() -> None:
    """Parse the options and follow the notebook."""
    parser = argparse.ArgumentParser(prog="python -m warthoth_lab.progress")
    parser.add_argument("kernel", help="owner/notebook")
    parser.add_argument("page", type=Path, help="HTML file to keep up to date")
    parser.add_argument("--title", default="Entrenamiento de WarThoth")
    options = parser.parse_args()
    follow_kaggle_training(options.kernel, options.page, options.title)


if __name__ == "__main__":
    run_progress_command()
