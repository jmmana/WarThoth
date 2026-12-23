"""Instruction in the answer format a reader was trained for."""

from warthoth_lab.inference.build_extraction_prompt import build_extraction_prompt
from warthoth_lab.inference.build_standard_prompt import build_standard_prompt

from .page_reader import PageReader


def build_reader_prompt(reader: PageReader, country: str | None) -> str:
    """Ask for the standard invoice, or for the internal one that base models and v0.1 answer."""
    if reader.is_standard:
        return build_standard_prompt(reader.extract_lead, country)
    return build_extraction_prompt(reader.extract_lead)
