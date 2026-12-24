"""Image of one PDF page, drawn with poppler."""

import subprocess

_DOTS_PER_INCH = 130


def render_pdf_page(data: bytes, page: int) -> bytes:
    """Return the JPEG of one page, counted from 1."""
    command = ["pdftoppm", "-jpeg", "-r", str(_DOTS_PER_INCH), "-f", str(page), "-l", str(page), "-"]
    return subprocess.run(command, input=data, capture_output=True, check=True).stdout
