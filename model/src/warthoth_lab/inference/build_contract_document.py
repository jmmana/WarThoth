"""Shaping of a model answer into the invoice contract."""

from .parse_printed_amount import parse_printed_amount
from .parse_printed_date import parse_printed_date

_TAX_CODES = ("IVA", "INC", "ICA", "RET_IVA", "RET_FUENTE", "RET_ICA", "OTHER")
_FAMILIES = ("invoice", "credit_note", "debit_note")
_TOTALS = ("subtotal", "discount_total", "charge_total", "tax_total", "withholding_total", "grand_total")


def _select_object(value: object) -> dict:
    """Return the value when it is an object, otherwise an empty one."""
    return value if isinstance(value, dict) else {}


def _read_text(value: object) -> str | None:
    """Return trimmed text, or None when empty or not a scalar."""
    if value is None or isinstance(value, (dict, list, bool)):
        return None
    return str(value).strip() or None


def _build_party(value: object) -> dict:
    """Build a contract party."""
    party = _select_object(value)
    return {"name": _read_text(party.get("name")), "tax_id": _read_text(party.get("tax_id"))}


def _build_taxes(value: object, has_contract_format: bool) -> list[dict]:
    """Build contract taxes, dropping template rows without a rate or an amount."""
    taxes = []
    for item in value if isinstance(value, list) else []:
        tax = _select_object(item)
        rate, amount = (parse_printed_amount(tax.get("rate"), is_rate=True),
                        parse_printed_amount(tax.get("amount"), has_contract_format=has_contract_format))
        if rate is None and amount is None:
            continue
        code = str(tax.get("code") or "").strip().upper()
        taxes.append({"code": code if code in _TAX_CODES else "OTHER", "rate": rate,
                      "taxable_base": parse_printed_amount(tax.get("taxable_base"),
                                                           has_contract_format=has_contract_format), "amount": amount,
                      "is_withholding": tax.get("is_withholding") is True or code.startswith("RET_")})
    return taxes


def _build_line(value: object, has_contract_format: bool) -> dict:
    """Build a contract line."""
    line = _select_object(value)
    built = {name: _read_text(line.get(name))
             for name in ("printed_line_number", "product_code", "description", "unit")}
    built |= {name: parse_printed_amount(line.get(name), has_contract_format=has_contract_format)
              for name in ("quantity", "unit_price", "discount", "taxable_base", "line_total")}
    return built | {"taxes": _build_taxes(line.get("taxes"), has_contract_format)}


def build_contract_document(answer: dict, has_contract_format: bool = False) -> dict:
    """Build a contract document changing only format; it never fills in a value the model left out."""
    header, totals = _select_object(answer.get("header")), _select_object(answer.get("totals"))
    currency = str(header.get("currency") or "").strip().upper()
    lines = answer.get("lines") if isinstance(answer.get("lines"), list) else []
    built_lines = [_build_line(line, has_contract_format) for line in lines]
    family = answer.get("family")
    return {
        "schema_version": "0.1",
        "family": family if family in _FAMILIES else "invoice",
        "header": {
            "number": _read_text(header.get("number")),
            "issue_date": parse_printed_date(header.get("issue_date")),
            "due_date": parse_printed_date(header.get("due_date")),
            "currency": currency if len(currency) == 3 and currency.isascii() and currency.isalpha() else None,
            "purchase_order_reference": _read_text(header.get("purchase_order_reference")),
        },
        "issuer": _build_party(answer.get("issuer")),
        "receiver": _build_party(answer.get("receiver")),
        "lines": [line for line in built_lines if any(line.values())],
        "header_taxes": _build_taxes(answer.get("header_taxes"), has_contract_format),
        "totals": {name: parse_printed_amount(totals.get(name), has_contract_format=has_contract_format) for name in _TOTALS},
        "field_states": {},
    }
