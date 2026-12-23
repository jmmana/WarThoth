"""Verification of one installed version against its manifest."""

import json
from pathlib import Path

from warthoth_lab.inference.list_model_settings import list_model_settings

from ..engine_error import EngineError
from .build_model_directory import build_model_directory
from .check_adapter_contents import check_adapter_contents
from .hash_model_file import hash_model_file


def verify_model(root: Path, name: str, version: str) -> dict:
    """Return the manifest if files, hashes and pinned base are all unchanged."""
    directory = build_model_directory(root, name, version)
    if not directory.is_dir():
        raise EngineError("model", "not_installed", f"{name} {version} is not installed.")
    try:
        manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
        files, base_name = manifest["files"], manifest["base"]["name"]
        base = list_model_settings()[base_name]
        entries = list(directory.iterdir())
        intact = (
            not directory.is_symlink() and not any(entry.is_symlink() for entry in entries)
            and {entry.name for entry in entries} == {*files, "manifest.json"}
            and {"adapter_config.json", "adapter_model.safetensors"} <= set(files)
            and (manifest["name"], manifest["version"]) == (name, version)
            and manifest["base"] == {"name": base_name, "repository": base["repository"],
                                     "revision": base["revision"]}
            and all(hash_model_file(directory / file) == digest for file, digest in files.items()))
        if intact:
            check_adapter_contents(directory, base_name, base["repository"], base["revision"])
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise EngineError("model", "verification_failed", f"{name} {version} cannot be read.") from error
    if not intact:
        raise EngineError("model", "verification_failed", f"{name} {version} does not match its manifest.")
    return manifest
