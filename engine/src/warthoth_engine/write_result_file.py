"""Atomic writing of one result."""

import json
import os
import tempfile
from pathlib import Path


def write_result_file(path: Path, result: dict) -> None:
    """Write the result readable by its owner only; readers never see a partial file."""
    handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=".warthoth-", suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as target:
            target.write(json.dumps(result, ensure_ascii=False, indent=1) + "\n")
            target.flush()
            os.fsync(target.fileno())
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)
