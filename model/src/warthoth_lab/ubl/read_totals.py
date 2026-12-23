"""Monetary totals of a document."""

from decimal import Decimal
from xml.etree.ElementTree import Element

from .format_decimal import format_decimal
from .read_element_text import read_element_text
from .ubl_namespaces import NAMESPACES

_WITHHOLDING_SCHEMES = ("05", "06", "07")


def _add_tax_amounts(totals: list[Element], name: str, warnings: list[str]) -> str | None:
    """Return the amount of one tax total, or the exact sum of several."""
    amounts = [format_decimal(read_element_text(total, "cbc:TaxAmount")) for total in totals]
    if not amounts or None in amounts:
        return None
    if len(amounts) == 1:
        return amounts[0]
    warnings.append(f"{name}_summed")
    return format(sum(map(Decimal, amounts)), "f")


def _is_withholding_total(total: Element) -> bool:
    """Tell whether a TaxTotal holds only withholding schemes."""
    schemes = [
        read_element_text(subtotal, "cac:TaxCategory/cac:TaxScheme/cbc:ID")
        for subtotal in total.findall("cac:TaxSubtotal", NAMESPACES)
    ]
    return bool(schemes) and all(scheme in _WITHHOLDING_SCHEMES for scheme in schemes)


def read_totals(root: Element, document_kind: str, warnings: list[str]) -> dict:
    """Return the contract totals from the monetary total element of the document kind."""
    element_name = "cac:RequestedMonetaryTotal" if document_kind == "DebitNote" else "cac:LegalMonetaryTotal"
    monetary = root.find(element_name, NAMESPACES)
    if monetary is None:
        warnings.append("monetary_total_missing")

    def read_amount(name: str) -> str | None:
        """Read one amount of the monetary total."""
        return format_decimal(read_element_text(monetary, f"cbc:{name}"))

    if (read_amount("PrepaidAmount") or "0").strip("0."):
        warnings.append("prepaid_amount_present")
    tax_totals = root.findall("cac:TaxTotal", NAMESPACES)
    withholdings = root.findall("cac:WithholdingTaxTotal", NAMESPACES)
    withholdings += [total for total in tax_totals if _is_withholding_total(total)]
    tax_totals = [total for total in tax_totals if not _is_withholding_total(total)]
    return {
        "subtotal": read_amount("LineExtensionAmount"),
        "discount_total": read_amount("AllowanceTotalAmount"),
        "charge_total": read_amount("ChargeTotalAmount"),
        "tax_total": _add_tax_amounts(tax_totals, "tax_total", warnings),
        "withholding_total": _add_tax_amounts(withholdings, "withholding_total", warnings),
        "grand_total": read_amount("PayableAmount"),
    }
