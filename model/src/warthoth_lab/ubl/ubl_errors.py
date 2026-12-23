"""Typed errors of the reader; none of them carries document content."""


class UblReadError(ValueError):
    """A document that the reader does not turn into a label."""


class UnsupportedDocumentError(UblReadError):
    """The document is not an invoice, credit note or debit note."""

    def __init__(self, document_kind: str) -> None:
        """Keep the document kind only."""
        super().__init__(document_kind)
        self.document_kind = document_kind


class UnsafeDocumentError(UblReadError):
    """The input has a DOCTYPE or exceeds a safety limit."""


class InvalidDocumentError(UblReadError):
    """The input is not a readable ZIP or XML document."""
