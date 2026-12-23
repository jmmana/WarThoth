"""Conversion of one label of the invoices-es-synthetic dataset."""

from ..inference.build_contract_document import build_contract_document

_FAMILIES = {"factura": "invoice", "factura_simplificada": "invoice", "rectificativa": "credit_note"}
# The pages may print these values but the dataset does not annotate them, so they are never asked for.
_NEVER_ANNOTATED = (
    "header.due_date", "header.purchase_order_reference", "header_taxes",
    "lines.printed_line_number", "lines.product_code", "lines.unit", "lines.discount",
    "lines.taxes.taxable_base", "lines.taxes.amount",
    "totals.subtotal", "totals.discount_total", "totals.charge_total", "totals.tax_total",
    "totals.withholding_total",
)


def convert_spanish_invoice(label: dict, metadata: dict) -> tuple[dict, list[str]] | None:
    """Return the contract reference and its unannotated fields, or None when the page does not fit the contract."""
    # Their total is net of withholdings and the contract asks for the total before them.
    has_withholding = label["withholding"]["amount"] is not None
    if label["document_type"] not in _FAMILIES or metadata["illegible"] or has_withholding:
        return None
    unprinted = set(metadata["unprinted"])
    omitted = list(_NEVER_ANNOTATED)
    # The dataset removes the dashes of some printed identifiers.
    if metadata["layout"].get("tax_id_style") != "plain":
        omitted += ["issuer.tax_id", "receiver.tax_id"]
    amount_field, other_field = (("line_total", "taxable_base") if metadata["prices_include_vat"]
                                 else ("taxable_base", "line_total"))
    omitted.append(f"lines.{other_field}")

    def select_printed(name: str, value: object) -> object:
        """Return the value unless the page leaves it out."""
        return None if name in unprinted else value

    lines = [{
        "description": line["description"],
        "quantity": select_printed("lines.quantity", line["quantity"]),
        "unit_price": select_printed("lines.unit_price", line["unit_price"]),
        amount_field: line["amount"],
        "taxes": [] if "lines.vat_rate" in unprinted else [{"code": "IVA", "rate": line["vat_rate"]}],
    } for line in label["lines"]]
    reference = build_contract_document({
        "family": _FAMILIES[label["document_type"]],
        "header": {"number": select_printed("invoice_number", label["invoice_number"]),
                   "issue_date": select_printed("issue_date", label["issue_date"]), "currency": label["currency"]},
        "issuer": {"name": label["supplier"]["name"],
                   "tax_id": select_printed("supplier.tax_id", label["supplier"]["tax_id"])},
        "receiver": label["customer"],
        "lines": lines,
        "totals": {"grand_total": label["total"]},
    }, has_contract_format=True)
    return reference, omitted
