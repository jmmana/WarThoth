"""Typed template of the standard invoice for the models that take one."""


def build_typed_template() -> dict:
    """Build the standard invoice with a value type in every field, as NuExtract documents them."""
    text = "verbatim-string"
    # Asked as a number, a printed 1,385 came back as 1385; the text keeps the separators.
    number = text
    party = {"name": text, "tax_id": text}
    tax = {"type": ["vat", "consumption", "withholding", "other"], "name": text, "rate": number,
           "taxable_base": number, "amount": number}
    return {
        "country": "country", "document_type": ["invoice", "credit_note", "debit_note"], "number": text,
        "issue_date": "date", "due_date": "date", "currency": "currency", "purchase_order_reference": text,
        "issuer": party, "receiver": party,
        "lines": [{"line_number": text, "product_code": text, "description": text, "quantity": number, "unit": text,
                   "unit_price": number, "discount": number, "taxable_base": number, "total": number,
                   "taxes": [tax]}],
        "taxes": [tax],
        "totals": {"subtotal": number, "discount": number, "charges": number, "tax": number,
                   "withholding": number, "total": number},
    }
