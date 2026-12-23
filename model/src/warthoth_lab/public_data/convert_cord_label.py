"""Conversion of one label of the CORD receipts."""

import re

from ..inference.build_contract_document import build_contract_document

# CORD annotates products and totals only; the shop, the date and the number were blurred or left out.
_NEVER_ANNOTATED = ["family", "header", "issuer", "receiver", "header_taxes", "lines.printed_line_number",
                    "lines.unit", "lines.discount", "lines.taxable_base", "lines.taxes", "totals.charge_total",
                    "totals.withholding_total"]


def _read_rupiah(text: object) -> str:
    """Return a rupiah amount in contract format; both marks separate thousands and cents are always zero."""
    if not isinstance(text, str):
        return ""
    digits = re.sub(r"[^\d.,]", "", re.sub(r"(?i)^\W*rp\.?", "", text))
    digits = re.sub(r"[.,]00$", "", digits) if re.search(r"[.,]\d{3}[.,]00$|^\d+[.,]00$", digits) else digits
    return re.sub(r"[.,]", "", digits) if re.fullmatch(r"\d{1,3}([.,]\d{3})+|\d+", digits) else ""


def _read_quantity(text: object) -> str:
    """Return a whole quantity such as 2, 2x or 2.00."""
    match = re.fullmatch(r"\W*[xX]?\s*(\d{1,3})([.,]0+)?\s*[xX]?\W*", text) if isinstance(text, str) else None
    return match[1] if match else ""


def convert_cord_label(label: dict) -> tuple[dict, list[str]] | None:
    """Return the contract reference and its unannotated fields, or None when a value cannot be read safely."""
    menu, totals, before = label.get("menu"), label.get("total"), label.get("sub_total") or {}
    menu = [menu] if isinstance(menu, dict) else menu
    if not menu or not isinstance(totals, dict) or not isinstance(before, dict):
        return None
    lines = []
    for item in menu:
        # Products with extras inside, or with two values for one field, have no single line to compare with.
        if not isinstance(item, dict) or "sub" in item or not isinstance(item.get("nm"), str):
            return None
        price = _read_rupiah(item.get("price"))
        if not price or ("cnt" in item and not _read_quantity(item["cnt"])) or (
                "unitprice" in item and not _read_rupiah(item["unitprice"])):
            return None
        lines.append({"product_code": item.get("num"), "description": item["nm"],
                      "quantity": _read_quantity(item.get("cnt")), "unit_price": _read_rupiah(item.get("unitprice")),
                      "line_total": price})
    values = {"subtotal": before.get("subtotal_price"), "discount_total": before.get("discount_price"),
              "tax_total": before.get("tax_price"), "grand_total": totals.get("total_price")}
    amounts = {name: _read_rupiah(value) for name, value in values.items()}
    if not amounts["grand_total"] or any(value and not amounts[name] for name, value in values.items()):
        return None
    reference = build_contract_document({"lines": lines, "totals": amounts}, has_contract_format=True)
    return reference, list(_NEVER_ANNOTATED)
