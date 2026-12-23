"""Taxes and withholdings of a document or of one line."""

from xml.etree.ElementTree import Element

from .format_decimal import format_decimal
from .read_element_text import read_element_text
from .ubl_namespaces import NAMESPACES

_TAX_CODES = {"01": "IVA", "03": "ICA", "04": "INC", "05": "RET_IVA", "06": "RET_FUENTE", "07": "RET_ICA"}
_WITHHOLDING_CODES = ("RET_IVA", "RET_FUENTE", "RET_ICA")


def read_taxes(parent: Element, warnings: list[str]) -> list[dict]:
    """Return the taxes of the direct TaxTotal and WithholdingTaxTotal children of an element."""
    taxes = []
    for total_name in ("cac:TaxTotal", "cac:WithholdingTaxTotal"):
        for total in parent.findall(total_name, NAMESPACES):
            subtotals = total.findall("cac:TaxSubtotal", NAMESPACES)
            if not subtotals:
                warnings.append("tax_total_without_subtotal")
            for subtotal in subtotals:
                scheme = read_element_text(subtotal, "cac:TaxCategory/cac:TaxScheme/cbc:ID")
                code = _TAX_CODES.get(scheme, "OTHER")
                rate = read_element_text(subtotal, "cac:TaxCategory/cbc:Percent") or read_element_text(
                    subtotal, "cbc:Percent"
                )
                taxes.append(
                    {
                        "code": code,
                        "rate": format_decimal(rate, should_trim_zeros=True),
                        "taxable_base": format_decimal(read_element_text(subtotal, "cbc:TaxableAmount")),
                        "amount": format_decimal(read_element_text(subtotal, "cbc:TaxAmount")),
                        "is_withholding": total_name == "cac:WithholdingTaxTotal" or code in _WITHHOLDING_CODES,
                    }
                )
    return taxes
