"""Limits applied to an input file before it is processed."""

from dataclasses import dataclass


@dataclass(frozen=True)
class InputLimits:
    """Largest accepted file, page count, page size and XML rows, and the PDF render resolution."""

    max_bytes: int = 20_000_000
    max_pages: int = 10
    max_pixels: int = 25_000_000
    pdf_dpi: int = 150
    max_lines: int = 5_000
