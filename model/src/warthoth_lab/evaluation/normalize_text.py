"""Text normalization for tolerant comparison."""

import unicodedata


def normalize_text(value: object) -> str:
    """Return the text without case, accents or repeated whitespace."""
    decomposed = unicodedata.normalize("NFKD", str(value).casefold())
    return " ".join("".join(mark for mark in decomposed if not unicodedata.combining(mark)).split())
