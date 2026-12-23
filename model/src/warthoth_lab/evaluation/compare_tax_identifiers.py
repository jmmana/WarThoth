"""Comparison of tax identifiers with optional check digits."""

import re

from .normalize_text import normalize_text

_CHECK_DIGIT_PATTERN = re.compile(r"(.*[0-9])\s*-\s*[0-9]\s*")


def _normalize_identifier(value: str) -> str:
    """Keep only the letters and digits of a normalized identifier."""
    return "".join(character for character in normalize_text(value) if character.isalnum())


def compare_tax_identifiers(reference: str, predicted: str) -> bool:
    """Tell whether two tax identifiers name the same taxpayer."""
    if _normalize_identifier(reference) == _normalize_identifier(predicted):
        return True
    reference_match = _CHECK_DIGIT_PATTERN.fullmatch(reference)
    predicted_match = _CHECK_DIGIT_PATTERN.fullmatch(predicted)
    if bool(reference_match) == bool(predicted_match):
        return False
    if reference_match:
        return _normalize_identifier(reference_match[1]) == _normalize_identifier(predicted)
    return _normalize_identifier(predicted_match[1]) == _normalize_identifier(reference)
