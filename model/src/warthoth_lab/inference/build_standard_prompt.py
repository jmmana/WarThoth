"""Instruction that asks a model for the standard invoice of any country."""

import json

from ..contract.remove_omitted_fields import remove_omitted_fields
from ..standard.list_country_fields import list_country_fields

_PARTY = {"name": "", "tax_id": ""}
_TAX = {"type": "", "name": "", "rate": "", "taxable_base": "", "amount": ""}
_RULES = (
    "Rules: copy only what is printed and use null for anything that is not printed. "
    "document_type is invoice, credit_note or debit_note. Dates are YYYY-MM-DD. "
    "country is a two letter code and currency a three letter code. "
    "Amounts use a point for decimals and no thousands separator. "
    "Tax type is vat, consumption, withholding or other, and name is the printed tax name. "
    "Return every line item and only the JSON object."
)


def build_standard_prompt(lead: str, country: str | None = None, omitted: list[str] | tuple[str, ...] = ()) -> str:
    """Build the prompt with the declared country and its own fields, without the omitted fields."""
    # The document type is not known before reading, so the fields of every type are offered.
    own_fields = {field: "" for document_type in ("invoice", "credit_note", "debit_note")
                  for field in list_country_fields(country, document_type)}
    template = {
        "country": "", "document_type": "", "number": "", "issue_date": "", "due_date": "", "currency": "",
        "purchase_order_reference": "", "issuer": _PARTY, "receiver": _PARTY,
        "lines": [{"line_number": "", "product_code": "", "description": "", "quantity": "", "unit": "",
                   "unit_price": "", "discount": "", "taxable_base": "", "total": "", "taxes": [_TAX]}],
        "taxes": [_TAX],
        "totals": {"subtotal": "", "discount": "", "charges": "", "tax": "", "withholding": "", "total": ""},
        "country_fields": own_fields,
    }
    text = json.dumps(remove_omitted_fields(template, omitted), ensure_ascii=False, indent=1)
    return f"{lead}\nCountry: {country or 'not given'}\n{text}\n{_RULES}"
