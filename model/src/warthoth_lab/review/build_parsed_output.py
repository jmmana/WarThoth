"""Parsed answer of a model, for display only."""

import json
from decimal import Decimal


def build_parsed_output(result: dict) -> dict:
    """Build the object the evaluator compared, or an empty one when the case failed."""
    if result["failure"] is not None:
        return {}
    output = result["prediction"]["output"]
    if isinstance(output, str):
        output = json.loads(output, parse_float=Decimal)
    return output if isinstance(output, dict) else {}
