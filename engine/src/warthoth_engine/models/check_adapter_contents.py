"""Checks on the copied adapter against the pinned base model."""

import json
from pathlib import Path

from ..engine_error import EngineError


def check_adapter_contents(directory: Path, base_name: str, repository: str, revision: str) -> None:
    """Refuse weights that are not safetensors and settings made for another base or revision."""
    try:
        with (directory / "adapter_model.safetensors").open("rb") as source:
            length = int.from_bytes(source.read(8), "little")
            if not 2 <= length <= 100_000_000:
                raise ValueError("header length")
            json.loads(source.read(length))
    except (ValueError, RecursionError) as error:
        raise EngineError("model", "invalid_weights", "The weights are not a safetensors file.") from error
    try:
        config = json.loads((directory / "adapter_config.json").read_text(encoding="utf-8"))
        training_path = directory / "training-config.json"
        training = json.loads(training_path.read_text(encoding="utf-8")) if training_path.is_file() else {}
        matches = (config.get("base_model_name_or_path") == repository
                   and config.get("revision") in (None, revision)
                   and training.get("model", base_name) == base_name
                   and training.get("revision", revision) == revision)
    except (ValueError, AttributeError, RecursionError) as error:
        raise EngineError("model", "invalid_adapter", "An adapter settings file is not a JSON object.") from error
    if not matches:
        raise EngineError("model", "base_mismatch", f"The adapter was not made for the pinned '{base_name}'.")
