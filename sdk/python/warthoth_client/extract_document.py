"""POST /v1/extractions."""

import os
import secrets
from pathlib import Path

from .send_api_request import send_api_request


def extract_document(path: str | os.PathLike, *, country: str | None = None, token: str | None = None,
                     port: int = 8765, timeout: float = 300) -> dict:
    """Send one invoice file, with its two-letter country if known; amounts are decimal strings."""
    boundary = secrets.token_hex(16)
    # The Engine ignores the file name, so the real one is never sent.
    body = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="upload"\r\n'
            "Content-Type: application/octet-stream\r\n\r\n").encode("ascii")
    body += Path(path).read_bytes()
    if country:
        body += f'\r\n--{boundary}\r\nContent-Disposition: form-data; name="country"\r\n\r\n{country}'.encode()
    body += f"\r\n--{boundary}--\r\n".encode("ascii")
    return send_api_request("POST", "/v1/extractions", token, port, timeout, body,
                            f"multipart/form-data; boundary={boundary}")
