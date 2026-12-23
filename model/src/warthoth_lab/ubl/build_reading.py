"""Contract dictionary and metadata of a parsed document."""

import re
from xml.etree.ElementTree import Element

from .format_date import format_date
from .invoice_reading import InvoiceReading
from .list_invalid_values import list_invalid_values
from .read_country_values import read_country_values
from .read_element_text import read_element_text
from .read_line import read_line
from .read_party import read_party
from .read_taxes import read_taxes
from .read_totals import read_totals
from .ubl_namespaces import NAMESPACES

_FAMILIES = {"Invoice": "invoice", "CreditNote": "credit_note", "DebitNote": "debit_note"}


def _read_due_date(root: Element, warnings: list[str]) -> str | None:
    """Return the single due date of the document or of its payment means."""
    due_date = format_date(read_element_text(root, "cbc:DueDate"))
    if due_date:
        return due_date
    payment_dates = {
        format_date(read_element_text(means, "cbc:PaymentDueDate"))
        for means in root.findall("cac:PaymentMeans", NAMESPACES)
    } - {None}
    if len(payment_dates) > 1:
        warnings.append("several_due_dates")
        return None
    return next(iter(payment_dates), None)


def build_reading(root: Element, document_kind: str) -> InvoiceReading:
    """Build the reading of an invoice, credit note or debit note root."""
    warnings: list[str] = [f"invalid_value:{name}" for name in list_invalid_values(root)]
    field_states: dict[str, str] = {}
    issue_date = format_date(read_element_text(root, "cbc:IssueDate"))
    currency = read_element_text(root, "cbc:DocumentCurrencyCode")
    if currency and not re.fullmatch("[A-Z]{3}", currency):
        currency = None
        field_states["/header/currency"] = "unreadable"
    issuer = read_party(root, "cac:AccountingSupplierParty")
    receiver = read_party(root, "cac:AccountingCustomerParty")
    line_elements = root.findall(f"cac:{document_kind}Line", NAMESPACES)
    if not line_elements:
        warnings.append("no_lines")
    extraction = {
        "schema_version": "0.1",
        "family": _FAMILIES[document_kind],
        "header": {
            "number": read_element_text(root, "cbc:ID"),
            "issue_date": issue_date,
            "due_date": _read_due_date(root, warnings),
            "currency": currency,
            "purchase_order_reference": read_element_text(root, "cac:OrderReference/cbc:ID"),
        },
        "issuer": issuer,
        "receiver": receiver,
        "lines": [
            read_line(line, document_kind, f"/lines/{index}", field_states, warnings)
            for index, line in enumerate(line_elements)
        ],
        "header_taxes": read_taxes(root, warnings),
        "totals": read_totals(root, document_kind, warnings),
        "field_states": field_states,
    }
    country, country_values = read_country_values(root, document_kind)
    return InvoiceReading(
        extraction=extraction,
        document_kind=document_kind,
        cufe=read_element_text(root, "cbc:UUID"),
        issue_date=issue_date,
        issuer_nit=issuer["tax_id"],
        receiver_nit=receiver["tax_id"],
        warnings=list(dict.fromkeys(warnings)),
        country=country,
        country_values=country_values,
    )
