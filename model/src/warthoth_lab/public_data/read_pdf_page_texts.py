"""Text layer of a PDF, page by page, read with poppler."""

import subprocess


def read_pdf_page_texts(data: bytes) -> list[str]:
    """Return the text of every page."""
    result = subprocess.run(["pdftotext", "-", "-"], input=data, capture_output=True, check=True)
    return result.stdout.decode("utf-8", "replace").split("\f")[:-1]
