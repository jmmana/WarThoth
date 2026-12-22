"""Reading of a ZIP that holds one PDF and one XML."""

import zipfile
import zlib
from dataclasses import replace
from pathlib import Path

from .invoice_reading import InvoiceReading
from .parse_document_tree import MAXIMUM_XML_BYTES
from .read_invoice_xml import read_invoice_xml
from .ubl_errors import InvalidDocumentError, UnsafeDocumentError

MAXIMUM_MEMBERS = 10
MAXIMUM_TOTAL_BYTES = 50 * 1024 * 1024


def read_invoice_package(zip_path: str | Path) -> InvoiceReading:
    """Read the only XML of a ZIP in memory, never extracting to disk."""
    try:
        with zipfile.ZipFile(zip_path) as archive:
            members = [member for member in archive.infolist() if not member.is_dir()]
            if len(members) > MAXIMUM_MEMBERS:
                raise UnsafeDocumentError("too_many_members")
            if sum(member.file_size for member in members) > MAXIMUM_TOTAL_BYTES:
                raise UnsafeDocumentError("package_too_large")
            xml_members = [member for member in members if member.filename.lower().endswith(".xml")]
            if len(xml_members) != 1:
                raise InvalidDocumentError("expected_one_xml")
            if xml_members[0].file_size > MAXIMUM_XML_BYTES:
                raise UnsafeDocumentError("xml_too_large")
            with archive.open(xml_members[0]) as stream:
                data = stream.read(MAXIMUM_XML_BYTES + 1)
            pdf_total = sum(member.filename.lower().endswith(".pdf") for member in members)
    except (zipfile.BadZipFile, zlib.error, NotImplementedError, RuntimeError, EOFError):
        raise InvalidDocumentError("unreadable_zip") from None
    reading = read_invoice_xml(data)
    if pdf_total != 1:
        return replace(reading, warnings=[*reading.warnings, "expected_one_pdf"])
    return reading
