"""One detail line of a document."""

from xml.etree.ElementTree import Element

from .format_decimal import format_decimal
from .read_element_text import read_element_text
from .read_taxes import read_taxes
from .ubl_namespaces import NAMESPACES

_QUANTITY_NAMES = {"Invoice": "InvoicedQuantity", "CreditNote": "CreditedQuantity", "DebitNote": "DebitedQuantity"}


def read_line(line: Element, document_kind: str, pointer: str, field_states: dict, warnings: list[str]) -> dict:
    """Return one contract line and record why any value could not be taken from the XML."""
    quantity_path = f"cbc:{_QUANTITY_NAMES[document_kind]}"
    quantity = line.find(quantity_path, NAMESPACES)
    unit = None if quantity is None else quantity.get("unitCode", "").strip() or None
    if unit and unit.isdigit():
        unit = None
        field_states[f"{pointer}/unit"] = "not_supported"
    discounts = [
        format_decimal(read_element_text(allowance, "cbc:Amount"))
        for allowance in line.findall("cac:AllowanceCharge", NAMESPACES)
        if read_element_text(allowance, "cbc:ChargeIndicator") == "false"
    ]
    if len(discounts) > 1:
        field_states[f"{pointer}/discount"] = "not_supported"
        warnings.append("several_line_discounts")
    base_quantity = format_decimal(read_element_text(line, "cac:Price/cbc:BaseQuantity"), should_trim_zeros=True)
    billed_quantity = format_decimal(read_element_text(line, quantity_path), should_trim_zeros=True)
    if base_quantity not in (None, "1", billed_quantity):
        warnings.append("price_base_quantity_not_one")
    descriptions = [" ".join((item.text or "").split()) for item in line.findall("cac:Item/cbc:Description", NAMESPACES)]
    taxes = read_taxes(line, warnings)
    taxable_base = format_decimal(read_element_text(line, "cbc:LineExtensionAmount"))
    has_charged_tax = any((tax["amount"] or "").strip("-0.") for tax in taxes)
    if has_charged_tax:
        field_states[f"{pointer}/line_total"] = "not_supported"
    return {
        "printed_line_number": read_element_text(line, "cbc:ID"),
        "product_code": read_element_text(line, "cac:Item/cac:SellersItemIdentification/cbc:ID")
        or read_element_text(line, "cac:Item/cac:StandardItemIdentification/cbc:ID"),
        "description": " ".join(filter(None, descriptions)) or None,
        "quantity": billed_quantity,
        "unit": unit,
        "unit_price": format_decimal(read_element_text(line, "cac:Price/cbc:PriceAmount")),
        "discount": discounts[0] if len(discounts) == 1 else None,
        "taxable_base": taxable_base,
        "taxes": taxes,
        "line_total": None if has_charged_tax else taxable_base,
    }
