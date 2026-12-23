"""Generated Argentine invoices of the facturas-argentinas dataset."""

import json
from collections.abc import Iterator
from pathlib import Path

from ..inference.build_contract_document import build_contract_document

# Not printed by every template, or printed as one amount whose rate is unknown.
_NEVER_ANNOTATED = ["family", "header.due_date", "header.purchase_order_reference", "header_taxes",
                    "lines.printed_line_number", "lines.taxes", "totals.discount_total", "totals.charge_total",
                    "totals.withholding_total"]


def _convert_label(label: dict) -> tuple[dict, list[str]]:
    """Return the contract reference and its unannotated fields."""
    # Only the invoice of type A prints its lines without tax.
    amount_field, other_field = (("taxable_base", "line_total") if label["tipo_comprobante"] == "A"
                                 else ("line_total", "taxable_base"))
    lines = [{"product_code": item["codigo"], "description": item["descripcion"], "quantity": f"{item['cantidad']:g}",
              "unit": item["unidad"], "unit_price": f"{item['precio_unitario']:.2f}",
              "discount": f"{item['importe_bonificacion']:.2f}", amount_field: f"{item['subtotal']:.2f}"}
             for item in label["items"]]
    amounts = label["importes"]
    reference = build_contract_document({
        "header": {"number": label["documento_id"], "issue_date": label["fecha_emision"], "currency": label["moneda"]},
        "issuer": {"name": label["emisor"]["razon_social"], "tax_id": label["emisor"]["cuit"]},
        "receiver": {"name": label["receptor"]["razon_social"], "tax_id": label["receptor"]["documento_numero"]},
        "lines": lines,
        "totals": {"subtotal": f"{amounts['importe_neto']:.2f}", "tax_total": f"{amounts['impuestos_total']:.2f}",
                   "grand_total": f"{amounts['importe_bruto']:.2f}"},
    }, has_contract_format=True)
    return reference, [*_NEVER_ANNOTATED, f"lines.{other_field}"]


def list_argentine_invoices(source: Path) -> Iterator[dict]:
    """List every invoice that has its image."""
    for label in json.loads((source / "facturas.json").read_text(encoding="utf-8")):
        path = source / "jpg" / f"{label['documento_id']}.jpg"
        if path.exists():
            reference, omitted = _convert_label(label)
            yield {"id": f"ar-{label['documento_id']}", "read_image": path.read_bytes, "reference": reference,
                   "omitted_fields": omitted, "country": "AR", "seller": label["emisor"]["cuit"], "layout": "ar"}
