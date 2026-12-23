"""Validation of model output against the invoice extraction contract."""

import json
from functools import lru_cache
from pathlib import Path

from jsonschema import Draft202012Validator

SCHEMA_PATH = Path(__file__).with_name("invoice-extraction-v0.1.json")


@lru_cache(maxsize=1)
def _load_validator() -> Draft202012Validator:
    """Load the contract validator once."""
    return Draft202012Validator(json.loads(SCHEMA_PATH.read_text(encoding="utf-8")))


def list_contract_errors(extraction: object) -> list[str]:
    """Return readable contract errors; an empty list means the extraction is valid."""
    errors = sorted(_load_validator().iter_errors(extraction), key=lambda error: list(map(str, error.absolute_path)))
    return [f"/{'/'.join(map(str, error.absolute_path))}: {error.message}" for error in errors]
