"""Selection of the files of a local adapter folder that may be installed."""

from pathlib import Path

from ..engine_error import EngineError

_REQUIRED_FILES = ("adapter_config.json", "adapter_model.safetensors")
_OPTIONAL_FILES = ("training-config.json",)
_PICKLE_SUFFIXES = {".bin", ".pt", ".pth", ".pkl", ".pickle", ".ckpt", ".joblib", ".npy", ".npz"}


def list_adapter_files(folder: Path) -> list[Path]:
    """List the files to copy; refuse symlinks, pickle files and incomplete folders."""
    if folder.is_symlink() or not folder.is_dir():
        raise EngineError("model", "invalid_adapter", "The adapter must be a local folder, not a link.")
    for entry in folder.rglob("*"):
        if entry.is_symlink():
            raise EngineError("model", "symlink_refused", "The adapter folder contains a symbolic link.")
        if entry.suffix.lower() in _PICKLE_SUFFIXES:
            raise EngineError("model", "pickle_refused", "Only safetensors weights are accepted.")
    if not all((folder / name).is_file() for name in _REQUIRED_FILES):
        raise EngineError("model", "invalid_adapter", f"The adapter folder needs {', '.join(_REQUIRED_FILES)}.")
    return [folder / name for name in (*_REQUIRED_FILES, *_OPTIONAL_FILES) if (folder / name).is_file()]
