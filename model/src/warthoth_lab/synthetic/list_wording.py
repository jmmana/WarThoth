"""Printed wording variants of titles, field names and taxes."""

_WORDING = (
    {
        "invoice": "FACTURA ELECTRÓNICA DE VENTA", "credit_note": "NOTA CRÉDITO", "debit_note": "NOTA DÉBITO",
        "number": "No.", "issue_date": "Fecha de emisión", "due_date": "Fecha de vencimiento",
        "purchase_order_reference": "Orden de compra", "currency": "Moneda", "issuer": "Emisor",
        "receiver": "Cliente", "tax_id": "NIT", "printed_line_number": "Ítem", "product_code": "Código",
        "description": "Descripción", "quantity": "Cantidad", "unit": "Unidad", "unit_price": "Vr. unitario",
        "discount": "Descuento", "base": "Valor antes de imp.", "tax": "Impuesto", "tax_amount": "Vr. impuesto",
        "line_total": "Total línea", "subtotal": "Subtotal", "discount_total": "Descuentos aplicados",
        "charge_total": "Otros cargos", "tax_total": "Total impuestos", "withholding_total": "Total retenciones",
        "grand_total": "TOTAL FACTURA", "net": "Neto a pagar", "summary": "Resumen de impuestos",
        "RET_FUENTE": "ReteFuente", "RET_ICA": "ReteICA", "RET_IVA": "ReteIVA",
    },
    {
        "invoice": "Factura de venta", "credit_note": "Nota de crédito electrónica",
        "debit_note": "Nota de débito electrónica", "number": "Número", "issue_date": "Fecha",
        "due_date": "Vence", "purchase_order_reference": "O.C.", "currency": "Divisa", "issuer": "Vendedor",
        "receiver": "Señores", "tax_id": "Nit.", "printed_line_number": "#", "product_code": "Ref.",
        "description": "Concepto", "quantity": "Cant.", "unit": "U.M.", "unit_price": "Precio unit.",
        "discount": "Dcto.", "base": "Subtotal", "tax": "Imp.", "tax_amount": "Valor imp.",
        "line_total": "Total", "subtotal": "Base antes de impuestos", "discount_total": "Total descuentos",
        "charge_total": "Fletes y cargos", "tax_total": "Impuestos", "withholding_total": "Retenciones",
        "grand_total": "Valor total", "net": "Valor neto a girar", "summary": "Liquidación tributaria",
        "RET_FUENTE": "Retención en la fuente", "RET_ICA": "Retención de ICA", "RET_IVA": "Retención de IVA",
    },
    {
        "invoice": "FACTURA ELECTRÓNICA", "credit_note": "NOTA CRÉDITO ELECTRÓNICA",
        "debit_note": "NOTA DÉBITO ELECTRÓNICA", "number": "Documento N°", "issue_date": "Expedición",
        "due_date": "Pagar antes de", "purchase_order_reference": "Pedido", "currency": "Moneda",
        "issuer": "Facturado por", "receiver": "Adquiriente", "tax_id": "NIT", "printed_line_number": "Reg.",
        "product_code": "Cód.", "description": "Detalle", "quantity": "Cant", "unit": "Und.",
        "unit_price": "Valor unidad", "discount": "Desc.", "base": "Valor", "tax": "Tarifa",
        "tax_amount": "IVA/INC", "line_total": "Importe", "subtotal": "Total bruto",
        "discount_total": "Descuentos incluidos", "charge_total": "Cargos", "tax_total": "Total impuesto",
        "withholding_total": "Menos retenciones", "grand_total": "TOTAL", "net": "A pagar",
        "summary": "Impuestos y retenciones", "RET_FUENTE": "Rte. Fuente", "RET_ICA": "Rte. ICA",
        "RET_IVA": "Rte. IVA",
    },
)


def list_wording() -> tuple[dict, ...]:
    """List the wording sets that layouts choose from."""
    return _WORDING
