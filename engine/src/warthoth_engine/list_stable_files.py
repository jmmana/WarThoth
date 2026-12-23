"""Detection of files that have stopped growing."""

import time
from pathlib import Path


def _read_signature(path: Path) -> tuple[int, int] | None:
    """Return size and modification time, or None when the file is gone."""
    try:
        status = path.stat()
    except OSError:
        return None
    return status.st_size, status.st_mtime_ns


def list_stable_files(paths: list[Path], settle_seconds: float) -> tuple[list[Path], list[Path]]:
    """Wait once and split the files into unchanged ones and ones still changing."""
    before = {path: _read_signature(path) for path in paths}
    if paths:
        time.sleep(settle_seconds)
    stable, changing = [], []
    for path, signature in before.items():
        current = _read_signature(path)
        if current is not None:
            (stable if current == signature else changing).append(path)
    return stable, changing
