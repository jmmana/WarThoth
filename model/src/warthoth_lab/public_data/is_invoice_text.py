"""Filter for archives that mix invoices with other accounting papers."""

import re

_TITLE = re.compile(r"\b(invoice|statement of account|bill to|factura|rechnung|facture)\b", re.I)
_TOTAL = re.compile(r"\b(total|amount due|balance due|please pay|pay this amount|net amount)\b", re.I)
_AMOUNT = re.compile(r"\b[0-9]{1,3}(?:[,. ]?[0-9]{3})*[.,][0-9]{2}\b")
_OTHER_PAPER = re.compile(
    r"\b(purchase order|check request|voucher|requisition|expense report|credit memo|remittance advice|"
    r"payment authorization|request for payment|budget|contract summary|invoice approval)\b", re.I)


def is_invoice_text(text: str) -> bool:
    """Tell whether a page reads like one invoice with a total, and not like an internal form about one."""
    return bool(_TITLE.search(text) and _TOTAL.search(text) and len(_AMOUNT.findall(text)) >= 2
                and not _OTHER_PAPER.search(text[:400]))
