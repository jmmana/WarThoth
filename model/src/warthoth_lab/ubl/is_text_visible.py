"""Presence of a text value on a page."""

import re

from .normalize_text import normalize_text


def is_text_visible(value: str, normalized_text: str) -> bool:
    """Tell whether a value appears as whole words in normalized page text."""
    needle = normalize_text(value)
    if not needle:
        return False
    before = r"(?<![^\W_])" if needle[0].isalnum() else ""
    after = r"(?![^\W_])" if needle[-1].isalnum() else ""
    return re.search(before + re.escape(needle) + after, normalized_text) is not None
