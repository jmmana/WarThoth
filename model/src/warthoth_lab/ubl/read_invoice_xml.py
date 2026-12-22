"""Reading of one XML document, direct or attached."""

from .build_reading import build_reading
from .invoice_reading import InvoiceReading
from .parse_document_tree import parse_document_tree
from .read_element_text import read_element_text
from .ubl_errors import InvalidDocumentError
from .ubl_namespaces import NAMESPACES

ATTACHED_PATH = "cac:Attachment/cac:ExternalReference/cbc:Description"


def read_invoice_xml(data: bytes) -> InvoiceReading:
    """Read an invoice or note XML, unwrapping one AttachedDocument level."""
    root, document_kind = parse_document_tree(data)
    if document_kind == "AttachedDocument":
        element = root.find(ATTACHED_PATH, NAMESPACES)
        # read_element_text would collapse whitespace inside the embedded document.
        if element is None or read_element_text(root, ATTACHED_PATH) is None:
            raise InvalidDocumentError("attached_document_missing")
        root, document_kind = parse_document_tree(element.text.lstrip("\ufeff \t\r\n").encode("utf-8"), "utf-8")
        if document_kind == "AttachedDocument":
            raise InvalidDocumentError("attached_document_nested")
    return build_reading(root, document_kind)
