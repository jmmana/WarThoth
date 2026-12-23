"""Reading of a DIAN ZIP: one invoice XML and, usually, its PDF, all in memory."""

import io
import stat
import zipfile
import zlib
from pathlib import PurePosixPath

from warthoth_lab.ubl.parse_document_tree import MAXIMUM_XML_BYTES

from .engine_error import EngineError

MAXIMUM_ENTRIES = 10
MAXIMUM_EXPANDED_BYTES = 50 * 1024 * 1024


def _refuse(code: str, message: str) -> EngineError:
    """Build the input failure of a refused ZIP."""
    return EngineError("input", code, message)


def _check_members(archive: zipfile.ZipFile, members: list[zipfile.ZipInfo]) -> None:
    """Refuse the whole ZIP when any entry is unsafe."""
    if len(members) > MAXIMUM_ENTRIES:
        raise _refuse("too_many_entries", f"The ZIP has more than {MAXIMUM_ENTRIES} entries.")
    if sum(member.file_size for member in members) > MAXIMUM_EXPANDED_BYTES:
        raise _refuse("zip_too_large", f"The ZIP expands to more than {MAXIMUM_EXPANDED_BYTES} bytes.")
    for member in members:
        name = member.orig_filename.replace("\\", "/")
        is_link = stat.S_ISLNK(member.external_attr >> 16)
        if is_link or name.startswith("/") or ".." in name.split("/") or ":" in name.split("/")[0] or "\0" in name:
            raise _refuse("unsafe_path", "A ZIP entry points outside the package.")
        if member.flag_bits & 0x1:
            raise _refuse("zip_encrypted", "The ZIP is password protected; send it without a password.")
    for member in members:
        with archive.open(member) as stream:
            if member.filename.lower().endswith(".zip") or stream.read(4) == b"PK\x03\x04":
                raise _refuse("nested_zip", "A ZIP inside the ZIP is not opened.")


def read_zip_package(data: bytes) -> tuple[bytes, list[str]]:
    """Return the bytes of the only XML and the names of the PDF files, without writing to disk."""
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            members = [member for member in archive.infolist() if not member.is_dir()]
            _check_members(archive, members)
            # macOS adds hidden companions that carry the same extensions.
            documents = [member for member in members if not member.filename.startswith("__MACOSX/")
                         and not PurePosixPath(member.filename).name.startswith("._")]
            xml_members = [member for member in documents if member.filename.lower().endswith(".xml")]
            if not xml_members:
                raise _refuse("zip_without_xml", "The ZIP holds no XML.")
            if len(xml_members) > 1:
                raise _refuse("several_xml", "The ZIP holds several XML files; send one invoice per ZIP.")
            if xml_members[0].file_size > MAXIMUM_XML_BYTES:
                raise _refuse("xml_too_large", f"The XML exceeds {MAXIMUM_XML_BYTES} bytes.")
            with archive.open(xml_members[0]) as stream:
                xml = stream.read(MAXIMUM_XML_BYTES + 1)
    except (zipfile.BadZipFile, zlib.error, NotImplementedError, RuntimeError, EOFError, ValueError) as error:
        raise _refuse("damaged_zip", f"The ZIP cannot be read: {type(error).__name__}.") from error
    return xml, [PurePosixPath(member.filename).name for member in documents
                 if member.filename.lower().endswith(".pdf")]
