"""Answer the model has to learn for one reference."""

import json

_DERIVED_FIELDS = ("schema_version", "field_states")


def build_training_answer(reference: dict) -> str:
    """Build compact JSON with the fields of the extraction prompt, leaving out what code fills in."""
    answer = {name: value for name, value in reference.items() if name not in _DERIVED_FIELDS}
    return json.dumps(answer, ensure_ascii=False, separators=(",", ":"))
