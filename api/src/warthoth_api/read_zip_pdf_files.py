"""PDF files of a DIAN ZIP, read in memory and never extracted to disk."""

import io
import zipfile
import zlib
from pathlib import PurePosixPath

from warthoth_engine.engine_error import EngineError
from warthoth_engine.read_zip_package import read_zip_package


def read_zip_pdf_files(data: bytes, max_bytes: int) -> list[bytes]:
    """Return the PDF files of a ZIP the Engine accepts; one above max_bytes is left out."""
    # The Engine refuses unsafe, encrypted, nested or oversized packages before anything is read here.
    _, pdf_names = read_zip_package(data)
    contents = []
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            for member in archive.infolist():
                is_listed = PurePosixPath(member.filename).name in pdf_names
                if member.is_dir() or not is_listed or member.filename.startswith("__MACOSX/"):
                    continue
                if member.file_size <= max_bytes:
                    with archive.open(member) as stream:
                        contents.append(stream.read(max_bytes))
    except (zipfile.BadZipFile, zlib.error, NotImplementedError, RuntimeError, EOFError, ValueError) as error:
        raise EngineError("input", "damaged_zip", f"The ZIP cannot be read: {type(error).__name__}.") from error
    return contents
