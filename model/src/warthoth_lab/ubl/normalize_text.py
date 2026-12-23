"""Text comparable between XML values and PDF text."""

import unicodedata


def normalize_text(text: str) -> str:
    """Return text without accents or case and with single spaces."""
    decomposed = unicodedata.normalize("NFKD", text)
    plain = "".join(character for character in decomposed if not unicodedata.combining(character))
    return " ".join(plain.casefold().split())
