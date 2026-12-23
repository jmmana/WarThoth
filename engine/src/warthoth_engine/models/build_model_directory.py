"""Path of one installed version, safe against path traversal."""

import re
from pathlib import Path

from ..engine_error import EngineError

_SAFE_PART = re.compile(r"[a-z0-9][a-z0-9._-]{0,63}")


def build_model_directory(root: Path, name: str, version: str) -> Path:
    """Return ROOT/NAME/VERSION after checking both parts."""
    for part in (name, version):
        if not isinstance(part, str) or not _SAFE_PART.fullmatch(part):
            raise EngineError("model", "invalid_model_id", "Use lower case letters, digits, '.', '_' or '-'.")
    return root / name / version
