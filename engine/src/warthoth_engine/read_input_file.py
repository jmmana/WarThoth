"""Bounded reading of the input file."""

from pathlib import Path

from .engine_error import EngineError


def read_input_file(path: Path, max_bytes: int) -> bytes:
    """Read the bytes of a regular file that is within the size limit."""
    try:
        if not path.is_file():
            raise EngineError("input", "file_not_found", "The input is not a readable file.")
        with path.open("rb") as source:
            data = source.read(max_bytes + 1)
    except OSError as error:
        raise EngineError("input", "file_not_readable", type(error).__name__) from error
    if not data:
        raise EngineError("input", "file_empty", "The input file is empty.")
    if len(data) > max_bytes:
        raise EngineError("input", "file_too_large", f"The file exceeds {max_bytes} bytes.")
    return data
