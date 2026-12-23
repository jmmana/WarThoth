"""Prompt and answer of one manifest row in the format a model version learns."""

from ..inference.build_extraction_prompt import build_extraction_prompt
from .build_standard_example import build_standard_example
from .build_training_answer import build_training_answer


def build_training_example(row: dict, lead: str, is_standard: bool) -> tuple[str, str]:
    """Return the prompt and answer in the standard invoice format, or in the internal one of v0.1."""
    if is_standard:
        return build_standard_example(row, lead)
    # Public datasets annotate fewer fields, so the page is asked only for those.
    omitted = row.get("omitted_fields", ())
    return build_extraction_prompt(lead, omitted), build_training_answer(row["reference"], omitted)
