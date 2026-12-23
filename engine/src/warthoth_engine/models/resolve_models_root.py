"""Location of the installed models."""

import os
from pathlib import Path


def resolve_models_root(root: Path | None = None) -> Path:
    """Use the given root, else WARTHOTH_MODELS_DIR, else ~/.warthoth/models."""
    chosen = root or os.environ.get("WARTHOTH_MODELS_DIR") or Path.home() / ".warthoth" / "models"
    return Path(chosen).expanduser()
