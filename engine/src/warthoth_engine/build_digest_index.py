"""Index of the final results already written to the output folder."""

from pathlib import Path

from .read_stored_result import read_stored_result


def build_digest_index(target: Path) -> dict[tuple[str, str], tuple[str, str]]:
    """Map content digest and settings fingerprint to the result name and its decision."""
    index = {}
    for path in sorted(target.rglob("*.json")):
        stored = read_stored_result(path)
        if stored is not None:
            key, decision = stored
            index.setdefault(key, (path.relative_to(target).as_posix(), decision))
    return index
