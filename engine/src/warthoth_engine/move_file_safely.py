"""Moving of an original without ever overwriting a file."""

import os
import shutil
from itertools import count
from pathlib import Path


def move_file_safely(path: Path, destination: Path) -> Path:
    """Move a file to the destination, adding a number to the name when it is taken."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    for number in count(1):
        candidate = destination if number == 1 else destination.with_name(
            f"{destination.stem}-{number}{destination.suffix}")
        try:
            os.link(path, candidate)
        except FileExistsError:
            continue
        except OSError:  # Another device, or a file system without hard links.
            try:
                target = candidate.open("xb")
            except FileExistsError:
                continue
            try:
                with target, path.open("rb") as source:
                    shutil.copyfileobj(source, target)
                    target.flush()
                    os.fsync(target.fileno())
                shutil.copystat(path, candidate)
            except BaseException:
                candidate.unlink()
                raise
        # The content is safe under its new name before the old one is removed.
        path.unlink()
        return candidate
