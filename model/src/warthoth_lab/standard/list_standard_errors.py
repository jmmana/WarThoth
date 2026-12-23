"""Validation of the standard invoice."""

import json
from functools import lru_cache
from pathlib import Path

from jsonschema import Draft202012Validator

STANDARD_SCHEMA_PATH = Path(__file__).with_name("invoice-v1.0.json")


@lru_cache(maxsize=1)
def _load_validator() -> Draft202012Validator:
    """Load the validator once."""
    return Draft202012Validator(json.loads(STANDARD_SCHEMA_PATH.read_text(encoding="utf-8")))


def list_standard_errors(invoice: object) -> list[str]:
    """Return readable errors; an empty list means the invoice follows the standard format."""
    errors = sorted(_load_validator().iter_errors(invoice), key=lambda error: list(map(str, error.absolute_path)))
    return [f"/{'/'.join(map(str, error.absolute_path))}: {error.message}" for error in errors]
