"""Atomic installation of a local adapter folder."""

import json
import shutil
import tempfile
from pathlib import Path

from warthoth_lab.inference.list_model_settings import list_model_settings

from ..engine_error import EngineError
from .build_model_directory import build_model_directory
from .check_adapter_contents import check_adapter_contents
from .hash_model_file import hash_model_file
from .list_adapter_files import list_adapter_files


def install_model(root: Path, folder: Path, name: str, version: str, base_name: str,
                  licence: str = "not declared", answer_format: str = "internal") -> dict:
    """Copy the adapter into ROOT/NAME/VERSION with a manifest; never overwrite a version."""
    target = build_model_directory(root, name, version)
    base = list_model_settings().get(base_name)
    if not base or not base["extract_lead"]:
        raise EngineError("model", "unsupported_model", "This base model has no structured extraction.")
    if target.exists() or target.is_symlink():
        raise EngineError("model", "already_installed", f"{name} {version} is already installed.")
    sources = list_adapter_files(folder)
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    staging = Path(tempfile.mkdtemp(prefix=".install-", dir=target.parent))
    try:
        for source in sources:
            shutil.copyfile(source, staging / source.name, follow_symlinks=False)
        check_adapter_contents(staging, base_name, base["repository"], base["revision"])
        manifest = {
            "name": name, "version": version,
            "base": {"name": base_name, "repository": base["repository"], "revision": base["revision"]},
            "licence": licence, "answer_format": answer_format,
            "origin": {"kind": "local-folder", "folder": str(folder.resolve())},
            "files": {source.name: hash_model_file(staging / source.name) for source in sources},
        }
        (staging / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        staging.rename(target)
    finally:
        shutil.rmtree(staging, ignore_errors=True)
    return manifest
