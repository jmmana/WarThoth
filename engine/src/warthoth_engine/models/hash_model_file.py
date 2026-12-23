"""SHA-256 of one file."""

import hashlib
from pathlib import Path


def hash_model_file(path: Path) -> str:
    """Return the hexadecimal SHA-256 of the file, reading it in blocks."""
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()
