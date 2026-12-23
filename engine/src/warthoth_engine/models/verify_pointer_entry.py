"""Verification of a version recorded in the state file."""

from pathlib import Path

from ..engine_error import EngineError
from .build_model_directory import build_model_directory
from .hash_model_file import hash_model_file
from .verify_model import verify_model


def verify_pointer_entry(root: Path, entry: dict) -> dict:
    """Verify the version and that its manifest is the one that was activated."""
    manifest = verify_model(root, entry["name"], entry["version"])
    directory = build_model_directory(root, entry["name"], entry["version"])
    if hash_model_file(directory / "manifest.json") != entry["manifest_sha256"]:
        raise EngineError("model", "verification_failed", "The manifest changed after activation.")
    return manifest
