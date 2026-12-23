"""Names of the internal contract and of the standard invoice, in one place for both directions."""

HEADER = ("number", "issue_date", "due_date", "currency", "purchase_order_reference")
PARTY = ("name", "tax_id")
TAX = ("rate", "taxable_base", "amount")
# Internal name to standard name.
LINE = {"printed_line_number": "line_number", "product_code": "product_code", "description": "description",
        "quantity": "quantity", "unit": "unit", "unit_price": "unit_price", "discount": "discount",
        "taxable_base": "taxable_base", "line_total": "total"}
TOTALS = {"subtotal": "subtotal", "discount_total": "discount", "charge_total": "charges", "tax_total": "tax",
          "withholding_total": "withholding", "grand_total": "total"}
# Internal code to standard type and printed name.
TAX_KINDS = {"IVA": ("vat", "IVA"), "INC": ("consumption", "INC"), "ICA": ("other", "ICA"),
             "RET_IVA": ("withholding", "ReteIVA"), "RET_FUENTE": ("withholding", "ReteFuente"),
             "RET_ICA": ("withholding", "ReteICA"), "OTHER": ("other", None)}
