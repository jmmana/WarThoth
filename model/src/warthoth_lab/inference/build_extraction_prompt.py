"""Instruction that asks a model for the invoice contract."""

import json

from ..contract.remove_omitted_fields import remove_omitted_fields

_PARTY = {"name": "", "tax_id": ""}
_TAX = {"code": "", "rate": "", "taxable_base": "", "amount": "", "is_withholding": False}
_TEMPLATE = {
    "family": "",
    "header": {"number": "", "issue_date": "", "due_date": "", "currency": "", "purchase_order_reference": ""},
    "issuer": _PARTY,
    "receiver": _PARTY,
    "lines": [{"printed_line_number": "", "product_code": "", "description": "", "quantity": "", "unit": "",
               "unit_price": "", "discount": "", "taxable_base": "", "taxes": [_TAX], "line_total": ""}],
    "header_taxes": [_TAX],
    "totals": {"subtotal": "", "discount_total": "", "charge_total": "", "tax_total": "",
               "withholding_total": "", "grand_total": ""},
}
_RULES = (
    "Rules: copy only what is printed and use null for anything that is not printed. "
    "family is invoice, credit_note or debit_note. Dates are YYYY-MM-DD. currency is a three letter code. "
    "Amounts use a point for decimals and no thousands separator. "
    "Tax code is IVA, INC, ICA, RET_IVA, RET_FUENTE, RET_ICA or OTHER. "
    "Return every line item and only the JSON object."
)


def build_extraction_prompt(lead: str, omitted: list[str] | tuple[str, ...] = ()) -> str:
    """Build the extraction prompt from the lead sentence of a model, without the omitted fields."""
    template = remove_omitted_fields(_TEMPLATE, omitted)
    return f"{lead}\n{json.dumps(template, ensure_ascii=False, indent=1)}\n{_RULES}"
