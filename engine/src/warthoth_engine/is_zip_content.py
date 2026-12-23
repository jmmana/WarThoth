"""Recognition of a ZIP by content, never by file name."""

_SIGNATURES = (b"PK\x03\x04", b"PK\x05\x06")


def is_zip_content(data: bytes) -> bool:
    """Tell whether the first bytes are those of a ZIP."""
    return data.startswith(_SIGNATURES)
