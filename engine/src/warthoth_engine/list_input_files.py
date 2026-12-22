"""Files of the input folder that can be processed."""

import os
from pathlib import Path

_TEMPORARY_SUFFIXES = (".tmp", ".part", ".partial", ".crdownload", ".download", "~")


def list_input_files(folder: Path) -> list[Path]:
    """List regular files, skipping hidden, temporary and linked ones."""
    found = []
    for directory, subdirectories, names in os.walk(folder):
        subdirectories[:] = [name for name in subdirectories if not name.startswith(".")]
        for name in names:
            path = Path(directory, name)
            is_skipped = name.startswith((".", "~$")) or name.lower().endswith(_TEMPORARY_SUFFIXES)
            if not is_skipped and not path.is_symlink() and path.is_file():
                found.append(path)
    return sorted(found)
