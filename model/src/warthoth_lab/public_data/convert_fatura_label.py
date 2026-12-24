"""Conversion of one FATURA label to the invoice contract."""

import datetime
import re
from decimal import Decimal

from ..inference.build_contract_document import build_contract_document

_NEVER_ANNOTATED = ["family", "issuer.tax_id", "receiver.tax_id", "header.purchase_order_reference",
                    "totals.charge_total", "totals.withholding_total"]
_LINE = re.compile(r"(?P<description>\D.*?)\s+(?P<quantity>[0-9]+\.[0-9]{2})\s+\$?(?P<unit_price>[0-9]+\.[0-9]{2})")
_LINE_PARTS = ("printed_line_number", "product_code", "unit", "discount", "taxable_base", "line_total", "taxes")


def _read_text(label: dict, *names: str) -> str | None:
    """Return the text of the first annotated name."""
    texts = [label[name].get("text") for name in names if isinstance(label.get(name), dict)]
    return next((text.strip() for text in texts if text and text.strip()), None)


def _read_amount(text: str | None) -> str | None:
    """Read the amount after the last colon."""
    match = re.search(r"([0-9]+\.[0-9]{2})\b", (text or "").rpartition(":")[2])
    return match[1] if match else None


def _read_date(text: str | None) -> str | None:
    """Read a date such as 14-Apr-2022."""
    match = re.search(r"[0-9]{2}-[A-Z][a-z]{2}-[0-9]{4}", text or "")
    return datetime.datetime.strptime(match[0], "%d-%b-%Y").date().isoformat() if match else None


def _read_lines(text: str, subtotal: str | None) -> list[dict]:
    """Read the lines from the page text, only when they add up to the annotated subtotal."""
    lines = [match.groupdict() for match in map(_LINE.fullmatch, map(str.strip, text.splitlines())) if match]
    total = sum(Decimal(line["quantity"]) * Decimal(line["unit_price"]) for line in lines)
    return lines if subtotal and lines and total == Decimal(subtotal) else []


def convert_fatura_label(label: dict, is_header_enough: bool = False) -> tuple[dict, list[str]] | None:
    """Return the contract reference and its unannotated fields, or None without a date or any total.

    With is_header_enough, a template that prints no date or no total is kept when it has a number.

    The page text of the source lacks the seller, which was printed later; the images do show it.
    """
    number = (_read_text(label, "NUMBER") or "").split(" ")[-1]
    subtotal, total = _read_amount(_read_text(label, "SUB_TOTAL")), _read_amount(_read_text(label, "TOTAL"))
    issue_date = _read_date(_read_text(label, "DATE"))
    is_incomplete = issue_date is None or (subtotal is None and total is None)
    if is_incomplete and not (is_header_enough and re.search("[0-9]", number)):
        return None
    buyer = re.sub(r"^\s*(bill[ _]to|buyer)\s*:\s*", "", _read_text(label, "BUYER", "BILL_TO") or "", flags=re.I)
    tax_text = _read_text(label, "TAX") or ""
    rate, tax = re.search(r"\(([0-9.]+)%\)", tax_text), _read_amount(tax_text)
    currency = re.search(r"\b(USD|EUR)\b", _read_text(label, "TOTAL") or "")
    values = {
        "header.issue_date": issue_date,
        "header.number": number if re.search("[0-9]", number) else None,
        "issuer.name": _read_text(label, "SELLER_NAME"),
        "header.due_date": _read_date(_read_text(label, "DUE_DATE")),
        # A dollar sign alone does not say which dollar it is.
        "header.currency": currency[1] if currency else None,
        "receiver.name": buyer.splitlines()[0].strip() if buyer else None,
        "totals.subtotal": subtotal,
        "totals.grand_total": total,
        "totals.discount_total": _read_amount(_read_text(label, "DISCOUNT")),
        "totals.tax_total": tax,
        "header_taxes": [{"code": "IVA", "rate": rate[1], "amount": tax}] if rate and tax else None,
    }
    lines = _read_lines(_read_text(label, "OTHER") or "", subtotal)
    document = {"header": {}, "issuer": {}, "receiver": {}, "totals": {}, "lines": lines}
    for field, value in values.items():
        parent, _, name = field.rpartition(".")
        (document[parent] if parent else document)[name] = value
    omitted = [*_NEVER_ANNOTATED, *(field for field, value in values.items() if value is None)]
    omitted += [f"lines.{name}" for name in _LINE_PARTS] if lines else ["lines"]
    if values["header_taxes"]:
        omitted.append("header_taxes.taxable_base")
    return build_contract_document(document, has_contract_format=True), omitted
