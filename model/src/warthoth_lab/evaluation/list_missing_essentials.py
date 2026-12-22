"""Essential parts without which a prediction can never be accepted automatically."""

from .select_object_items import select_object_items


def list_missing_essentials(predicted: dict) -> list[str]:
    """List the JSON Pointers of the essential parts that the prediction left empty."""
    header = predicted.get("header")
    header = header if isinstance(header, dict) else {}
    missing = [f"/header/{name}" for name in ("number", "currency") if not header.get(name)]
    return missing + ([] if select_object_items(predicted, "lines") else ["/lines"])
