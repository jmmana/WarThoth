"""Atomic replacement of the state file."""

import json
import os
import tempfile
from pathlib import Path


def write_active_pointer(root: Path, pointer: dict) -> None:
    """Write to a temporary file and rename it over active.json."""
    handle, temporary = tempfile.mkstemp(prefix=".active-", dir=root)
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as target:
            json.dump(pointer, target, indent=2)
            target.flush()
            os.fsync(target.fileno())
        os.replace(temporary, root / "active.json")
    finally:
        Path(temporary).unlink(missing_ok=True)
