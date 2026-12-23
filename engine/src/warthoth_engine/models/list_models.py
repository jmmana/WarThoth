"""Inventory of the installed versions."""

from pathlib import Path


def list_models(root: Path) -> list[tuple[str, str]]:
    """List installed (name, version) pairs without verifying them."""
    return sorted((path.parent.parent.name, path.parent.name) for path in root.glob("*/*/manifest.json")
                  if not path.parent.name.startswith("."))
