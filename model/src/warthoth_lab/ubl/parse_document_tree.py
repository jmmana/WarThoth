"""Safe XML parsing with the standard library."""

from xml.etree.ElementTree import Element, TreeBuilder
from xml.parsers import expat

from .ubl_errors import InvalidDocumentError, UnsafeDocumentError, UnsupportedDocumentError
from .ubl_namespaces import READABLE_ROOTS, REJECTED_KINDS

MAXIMUM_XML_BYTES = 10 * 1024 * 1024
MAXIMUM_DEPTH = 64


def _format_qualified_name(name: str) -> str:
    """Turn an expat namespaced name into the ElementTree form."""
    return "{" + name if "}" in name else name


def parse_document_tree(data: bytes, encoding: str | None = None) -> tuple[Element, str]:
    """Parse untrusted XML and return its root and document kind, stopping early on unsafe or unwanted input."""
    if len(data) > MAXIMUM_XML_BYTES:
        raise UnsafeDocumentError("xml_too_large")
    builder = TreeBuilder()
    parser = expat.ParserCreate(encoding, "}")
    depth = 0
    document_kind = ""

    def check_doctype(*_: object) -> None:
        """Refuse any DOCTYPE, so no entity can ever be declared."""
        raise UnsafeDocumentError("doctype_not_allowed")

    def start_element(name: str, attributes: dict) -> None:
        """Check the root kind and depth, then open the element."""
        nonlocal depth, document_kind
        qualified_name = _format_qualified_name(name)
        if depth == 0:
            document_kind = READABLE_ROOTS.get(qualified_name, "")
            if not document_kind:
                local_name = name.rpartition("}")[2]
                raise UnsupportedDocumentError(local_name if local_name in REJECTED_KINDS else "Unknown")
        depth += 1
        if depth > MAXIMUM_DEPTH:
            raise UnsafeDocumentError("xml_too_deep")
        builder.start(qualified_name, {_format_qualified_name(key): value for key, value in attributes.items()})

    def close_element(name: str) -> None:
        """Close the element."""
        nonlocal depth
        depth -= 1
        builder.end(_format_qualified_name(name))

    parser.StartDoctypeDeclHandler = check_doctype
    parser.StartElementHandler = start_element
    parser.EndElementHandler = close_element
    parser.CharacterDataHandler = builder.data
    try:
        parser.Parse(data, True)
    except (expat.ExpatError, LookupError, ValueError) as error:
        if isinstance(error, (UnsafeDocumentError, UnsupportedDocumentError)):
            raise
        raise InvalidDocumentError("malformed_xml") from None
    return builder.close(), document_kind
