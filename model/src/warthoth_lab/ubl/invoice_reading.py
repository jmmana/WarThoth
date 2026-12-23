"""Result of reading one electronic document."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class InvoiceReading:
    """Candidate label of a document plus metadata that is not part of the contract."""

    extraction: dict
    document_kind: str
    cufe: str | None
    issue_date: str | None
    issuer_nit: str | None
    receiver_nit: str | None
    warnings: list[str] = field(default_factory=list)
    country: str | None = None
    country_values: dict = field(default_factory=dict)
