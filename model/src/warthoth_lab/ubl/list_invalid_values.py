"""Dates and amounts of an XML document that are written but cannot be read."""

from xml.etree.ElementTree import Element

from .format_date import format_date
from .format_decimal import format_decimal

_DATES = {"IssueDate", "DueDate", "PaymentDueDate"}
_NUMBERS = {"InvoicedQuantity", "CreditedQuantity", "DebitedQuantity", "BaseQuantity", "PriceAmount", "Percent",
            "LineExtensionAmount", "TaxableAmount", "TaxAmount", "TaxExclusiveAmount", "TaxInclusiveAmount",
            "AllowanceTotalAmount", "ChargeTotalAmount", "PayableAmount", "Amount"}


def list_invalid_values(root: Element) -> list[str]:
    """List the names of the elements whose text is not a valid date or number."""
    names = set()
    for element in root.iter():
        name = str(element.tag).rpartition("}")[2]
        reader = format_date if name in _DATES else format_decimal if name in _NUMBERS else None
        if reader and (element.text or "").strip() and reader(element.text.strip()) is None:
            names.add(name)
    return sorted(names)
