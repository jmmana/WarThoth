"""Command line of the training mix: python -m warthoth_lab.training.mix RECIPE OUTPUT."""

import argparse
import json
from pathlib import Path

from .build_training_mix import build_training_mix


def run_mix_command() -> None:
    """Parse the options, build the mix and print the count of each source."""
    parser = argparse.ArgumentParser(prog="python -m warthoth_lab.training.mix")
    parser.add_argument("recipe", type=Path)
    parser.add_argument("output", type=Path)
    options = parser.parse_args()
    recipe = json.loads(options.recipe.read_text(encoding="utf-8"))
    print(json.dumps(build_training_mix(recipe, options.output), indent=1))


if __name__ == "__main__":
    run_mix_command()
