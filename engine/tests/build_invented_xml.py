"""Invented UBL documents for the tests."""

_UBL = "urn:oasis:names:specification:ubl:schema:xsd:"


def build_invented_xml(kind: str = "Invoice", payable: str = "119000.00", prolog: str = "",
                       description: str = "Servicio inventado", line_count: int = 1) -> bytes:
    """Build a fictional invoice or note with one tax."""
    quantity = {"Invoice": "InvoicedQuantity", "CreditNote": "CreditedQuantity",
                "DebitNote": "DebitedQuantity"}[kind]
    monetary = "RequestedMonetaryTotal" if kind == "DebitNote" else "LegalMonetaryTotal"
    tax = ("<cac:TaxTotal><cbc:TaxAmount>19000.00</cbc:TaxAmount><cac:TaxSubtotal>"
           "<cbc:TaxableAmount>100000.00</cbc:TaxableAmount><cbc:TaxAmount>19000.00</cbc:TaxAmount>"
           "<cac:TaxCategory><cbc:Percent>19.00</cbc:Percent><cac:TaxScheme><cbc:ID>01</cbc:ID>"
           "</cac:TaxScheme></cac:TaxCategory></cac:TaxSubtotal></cac:TaxTotal>")
    line = (f'<cac:{kind}Line><cbc:ID>1</cbc:ID><cbc:{quantity} unitCode="NIU">1.00</cbc:{quantity}>'
            f"<cbc:LineExtensionAmount>100000.00</cbc:LineExtensionAmount>{tax}"
            f"<cac:Item><cbc:Description>{description}</cbc:Description></cac:Item>"
            f"<cac:Price><cbc:PriceAmount>100000.00</cbc:PriceAmount></cac:Price></cac:{kind}Line>")
    return (f'<?xml version="1.0" encoding="UTF-8"?>{prolog}<{kind} xmlns="{_UBL}{kind}-2" '
            f'xmlns:cac="{_UBL}CommonAggregateComponents-2" xmlns:cbc="{_UBL}CommonBasicComponents-2">'
            "<cbc:ID>TEST-1</cbc:ID><cbc:IssueDate>2026-01-15</cbc:IssueDate>"
            "<cbc:DocumentCurrencyCode>COP</cbc:DocumentCurrencyCode>"
            "<cac:AccountingSupplierParty><cac:Party><cac:PartyTaxScheme><cbc:RegistrationName>Proveedor Inventado"
            "</cbc:RegistrationName><cbc:CompanyID>999999999</cbc:CompanyID></cac:PartyTaxScheme></cac:Party>"
            f"</cac:AccountingSupplierParty>{tax}"
            f"<cac:{monetary}><cbc:LineExtensionAmount>100000.00</cbc:LineExtensionAmount>"
            f"<cbc:PayableAmount>{payable}</cbc:PayableAmount></cac:{monetary}>"
            f"{line * line_count}</{kind}>").encode("utf-8")
