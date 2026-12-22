"""Strict reading of a JSON request body."""

import json

from .api_error import ApiError


def _raise_on_constant(_name: str):
    """NaN and Infinity are not JSON."""
    raise ValueError


def parse_json_body(body: bytes) -> dict:
    """Return the JSON object of a body, or refuse it."""
    try:
        value = json.loads(body, parse_constant=_raise_on_constant)
        # A lone surrogate is accepted by the decoder but cannot be stored.
        json.dumps(value, ensure_ascii=False).encode("utf-8")
    except (ValueError, RecursionError) as error:
        raise ApiError(400, "invalid_request", "El cuerpo no es JSON válido.") from error
    if not isinstance(value, dict):
        raise ApiError(400, "invalid_request", "El cuerpo debe ser un objeto JSON.")
    return value
