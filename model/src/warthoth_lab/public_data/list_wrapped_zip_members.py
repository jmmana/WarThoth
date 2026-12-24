"""Index of a ZIP file over 4 GB that was written without ZIP64, so its offsets wrapped around."""

import struct
from pathlib import Path


def list_wrapped_zip_members(path: Path) -> dict[str, tuple[int, int, int]]:
    """Map every member of the central directory to its wrapped offset, compressed size and method."""
    size = path.stat().st_size
    with path.open("rb") as archive:
        archive.seek(size - 22)
        length = struct.unpack("<I", archive.read(22)[12:16])[0]
        archive.seek(size - 22 - length)
        directory = archive.read(length)
    members, position = {}, 0
    while directory[position:position + 4] == b"PK\x01\x02":
        method = struct.unpack_from("<H", directory, position + 10)[0]
        compressed = struct.unpack_from("<I", directory, position + 20)[0]
        lengths = struct.unpack_from("<HHH", directory, position + 28)
        offset = struct.unpack_from("<I", directory, position + 42)[0]
        name = directory[position + 46:position + 46 + lengths[0]].decode("utf-8", "replace")
        members[name] = (offset, compressed, method)
        position += 46 + sum(lengths)
    return members
