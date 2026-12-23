"""Defensive access to lists in untrusted model output."""


def select_object_items(container: dict, key: str) -> list[dict]:
    """Return the list under a key, replacing non-object items with empty objects."""
    items = container.get(key)
    if not isinstance(items, list):
        return []
    return [item if isinstance(item, dict) else {} for item in items]
