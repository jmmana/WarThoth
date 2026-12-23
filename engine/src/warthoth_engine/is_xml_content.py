"""Recognition of XML by content, never by file name."""

_BOMS = (b"\xef\xbb\xbf", b"\xff\xfe", b"\xfe\xff")


def is_xml_content(data: bytes) -> bool:
    """Tell whether the first bytes look like XML."""
    head = data[:4096]
    return head.startswith(_BOMS[1:]) or head.removeprefix(_BOMS[0]).lstrip().startswith(b"<")
