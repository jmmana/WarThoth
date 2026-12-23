"""Activation of an installed version."""

from pathlib import Path

from .build_model_directory import build_model_directory
from .hash_model_file import hash_model_file
from .read_active_pointer import read_active_pointer
from .verify_model import verify_model
from .write_active_pointer import write_active_pointer


def activate_model(root: Path, name: str, version: str) -> None:
    """Verify, then make the version active and remember the one it replaces."""
    verify_model(root, name, version)
    manifest_path = build_model_directory(root, name, version) / "manifest.json"
    entry = {"name": name, "version": version, "manifest_sha256": hash_model_file(manifest_path)}
    pointer = read_active_pointer(root)
    if pointer["active"] != entry:
        write_active_pointer(root, {"active": entry, "previous": pointer["active"]})
