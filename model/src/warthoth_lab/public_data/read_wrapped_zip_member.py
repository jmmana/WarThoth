"""Content of one member of a ZIP file with wrapped offsets."""

import struct
import zlib
from typing import BinaryIO


def read_wrapped_zip_member(archive: BinaryIO, name: str, entry: tuple[int, int, int]) -> bytes:
    """Return the content, looking for the member every 4 GB after its wrapped offset."""
    offset, compressed, method = entry
    size = archive.seek(0, 2)
    for position in range(offset, size, 1 << 32):
        archive.seek(position)
        header = archive.read(30)
        if header[:4] != b"PK\x03\x04":
            continue
        name_length, extra_length = struct.unpack("<HH", header[26:30])
        if archive.read(name_length).decode("utf-8", "replace") == name:
            archive.seek(extra_length, 1)
            data = archive.read(compressed)
            return zlib.decompress(data, -15) if method == 8 else data
    raise KeyError(name)
