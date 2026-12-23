"""Accounting view: parties, amounts and taxes, without posting accounts."""

import copy


def build_accounting_view(result: dict) -> tuple[dict, dict[str, str]]:
    """Return the accounting fields and where each one comes from."""
    document = copy.deepcopy(result["document"])
    header = document["header"]
    data = {
        "document_type": document["family"],
        "document_number": header["number"],
        "issue_date": header["issue_date"],
        "due_date": header["due_date"],
        "currency": header["currency"],
        "purchase_order_reference": header["purchase_order_reference"],
        "supplier": document["issuer"],
        "customer": document["receiver"],
        "amounts": document["totals"],
        "taxes": [tax for tax in document["header_taxes"] if not tax["is_withholding"]],
        "withholdings": [tax for tax in document["header_taxes"] if tax["is_withholding"]],
        "lines": [{name: line[name] for name in ("description", "quantity", "unit_price", "taxable_base", "taxes")}
                  for line in document["lines"]],
        # Nothing in an invoice says which ledger account or cost center applies.
        "accounts": None,
        "cost_center": None,
    }
    sources = {f"/{name}": f"/header/{name}" for name in
               ("issue_date", "due_date", "currency", "purchase_order_reference")}
    sources |= {"/document_number": "/header/number", "/supplier": "/issuer", "/customer": "/receiver",
                "/amounts": "/totals", "/lines": "/lines", "/accounts": "not_supported",
                "/cost_center": "not_supported"}
    return data, sources
