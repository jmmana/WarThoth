"""Answer the model has to learn for one reference."""

import json

from ..contract.remove_omitted_fields import remove_omitted_fields

_DERIVED_FIELDS = ("schema_version", "field_states")


def build_training_answer(reference: dict, omitted: list[str] | tuple[str, ...] = ()) -> str:
    """Build compact JSON with the fields of the extraction prompt, leaving out what code fills in."""
    answer = {name: value for name, value in reference.items() if name not in _DERIVED_FIELDS}
    return json.dumps(remove_omitted_fields(answer, omitted), ensure_ascii=False, separators=(",", ":"))
