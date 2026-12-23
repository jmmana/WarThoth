"""Reading of a result written by an earlier run."""

import json
from pathlib import Path


def read_stored_result(path: Path) -> tuple[tuple[str, str], str] | None:
    """Return digest, fingerprint and decision of a final result, or None when it must be redone."""
    try:
        result = json.loads(path.read_bytes())
        failure = result["failure"]
        # Faults of the model or the machine are retried; faults of the file are final.
        if failure is not None and failure["stage"] not in ("input", "parse"):
            return None
        metadata = result["metadata"]
        return (metadata["input_sha256"], metadata["settings_fingerprint"]), result["decision"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
