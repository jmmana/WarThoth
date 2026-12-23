"""Lookup of the active model for the Engine and the App."""

from pathlib import Path

from .build_model_directory import build_model_directory
from .read_active_pointer import read_active_pointer
from .resolve_models_root import resolve_models_root
from .verify_pointer_entry import verify_pointer_entry


def find_active_model(root: Path | None = None) -> tuple[str, Path] | None:
    """Return (base name, adapter directory), None if nothing is active; raise EngineError if altered."""
    root = resolve_models_root(root)
    entry = read_active_pointer(root)["active"]
    if not entry:
        return None
    manifest = verify_pointer_entry(root, entry)
    return manifest["base"]["name"], build_model_directory(root, entry["name"], entry["version"])
