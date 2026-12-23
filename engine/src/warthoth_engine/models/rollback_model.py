"""Return to the previously active version."""

from pathlib import Path

from ..engine_error import EngineError
from .read_active_pointer import read_active_pointer
from .verify_pointer_entry import verify_pointer_entry
from .write_active_pointer import write_active_pointer


def rollback_model(root: Path) -> dict:
    """Swap active and previous after verifying the previous one; return the new active entry."""
    pointer = read_active_pointer(root)
    if not pointer["previous"]:
        raise EngineError("model", "no_previous_model", "There is no previous version to return to.")
    verify_pointer_entry(root, pointer["previous"])
    write_active_pointer(root, {"active": pointer["previous"], "previous": pointer["active"]})
    return pointer["previous"]
