"""Boundary between the Engine and whatever model reads the pages."""

from typing import NamedTuple, Protocol

from PIL import Image


class Reading(NamedTuple):
    """Raw answer of a reader and whether it was cut before it ended."""

    raw_text: str
    is_cut: bool


class PageReader(Protocol):
    """A model, or a stand-in, that answers a prompt about page images."""

    model_id: str
    revision: str
    adapter: dict | None
    extract_lead: str
    # Whether it answers with the standard invoice instead of the internal document.
    is_standard: bool
    settings: dict

    def read_pages(self, images: list[Image.Image], prompt: str) -> Reading:
        """Answer the prompt about the pages."""
