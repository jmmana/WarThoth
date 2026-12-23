"""Reading of the JSON object inside a raw model answer."""

import json
from decimal import Decimal


def parse_model_json(answer: str) -> dict | None:
    """Return the first complete JSON object of the answer, or None; cut answers are not repaired."""
    start = answer.find("{")
    if start < 0:
        return None
    try:
        value, _ = json.JSONDecoder(parse_float=Decimal).raw_decode(answer[start:])
    except (ValueError, RecursionError):
        return None
    return value if isinstance(value, dict) else None
