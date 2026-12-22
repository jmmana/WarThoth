"""Visibility of a text that a table cell may break over several printed lines."""

from .normalize_text import normalize_text


def _is_word_printed(word: str, page_words: frozenset[str]) -> bool:
    """Tell whether the page prints the word whole or broken in two pieces."""
    return word in page_words or any(
        word[:position] in page_words and word[position:] in page_words for position in range(2, len(word) - 1))


def is_wrapped_text_visible(text: str, page_words: frozenset[str]) -> bool:
    """Tell whether every word of the text is printed, in any position of the page."""
    words = normalize_text(text).split()
    return bool(words) and all(_is_word_printed(word, page_words) for word in words)
