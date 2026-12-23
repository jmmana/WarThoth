"""State file that names the active and previous versions."""

import json
from pathlib import Path

from ..engine_error import EngineError


def read_active_pointer(root: Path) -> dict:
    """Return {"active": entry or None, "previous": entry or None}."""
    try:
        pointer = json.loads((root / "active.json").read_text(encoding="utf-8"))
        for key in ("active", "previous"):
            if pointer[key] is not None and set(pointer[key]) != {"name", "version", "manifest_sha256"}:
                raise ValueError("entry")
    except FileNotFoundError:
        return {"active": None, "previous": None}
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise EngineError("model", "invalid_state", "The active model file is damaged.") from error
    return pointer
