"""Tests of the UBL reader with small fictional documents."""

import json
import zipfile

import pytest

from warthoth_lab.contract.list_contract_errors import list_contract_errors
from warthoth_lab.ubl import (
    InvalidDocumentError,
    UnsafeDocumentError,
    UnsupportedDocumentError,
    filter_visible_fields,
    read_invoice_package,
    read_invoice_xml,
)

UBL = "urn:oasis:names:specification:ubl:schema:xsd:"
NAMESPACE_DECLARATIONS = (
    f'xmlns:cac="{UBL}CommonAggregateComponents-2" xmlns:cbc="{UBL}CommonBasicComponents-2" '
    f'xmlns:ext="{UBL}CommonExtensionComponents-2"'
)
DECOY = (
    "<ext:UBLExtensions><ext:UBLExtension><ext:ExtensionContent>"
    '<x:AccountingSupplierParty xmlns:x="urn:decoy"><x:Party>Decoy</x:Party></x:AccountingSupplierParty>'
    "<cac:AccountingSupplierParty><cac:Party><cac:PartyTaxScheme><cbc:CompanyID>111</cbc:CompanyID>"
    "</cac:PartyTaxScheme></cac:Party></cac:AccountingSupplierParty>"
    "</ext:ExtensionContent></ext:UBLExtension></ext:UBLExtensions>"
)


def build_tax(name: str, scheme: str, rate: str, base: str, amount: str) -> str:
    """Build one tax total element."""
    return (
        f"<cac:{name}><cbc:TaxAmount>{amount}</cbc:TaxAmount><cac:TaxSubtotal>"
        f"<cbc:TaxableAmount>{base}</cbc:TaxableAmount><cbc:TaxAmount>{amount}</cbc:TaxAmount>"
        f"<cac:TaxCategory><cbc:Percent>{rate}</cbc:Percent><cac:TaxScheme><cbc:ID>{scheme}</cbc:ID>"
        f"</cac:TaxScheme></cac:TaxCategory></cac:TaxSubtotal></cac:{name}>"
    )


def build_party(role: str, name: str, nit: str, digit: str) -> str:
    """Build one party element."""
    return (
        f"<cac:{role}><cac:Party><cac:PartyTaxScheme><cbc:RegistrationName>{name}</cbc:RegistrationName>"
        f'<cbc:CompanyID schemeID="{digit}" schemeName="31">{nit}</cbc:CompanyID>'
        f"</cac:PartyTaxScheme></cac:Party></cac:{role}>"
    )


def build_document(kind: str = "Invoice", line_total: int = 1, extra: str = "") -> bytes:
    """Build a fictional invoice or note."""
    quantity = {"Invoice": "Invoiced", "CreditNote": "Credited", "DebitNote": "Debited"}[kind]
    monetary = "RequestedMonetaryTotal" if kind == "DebitNote" else "LegalMonetaryTotal"
    lines = "".join(
        f"<cac:{kind}Line><cbc:ID>{number}</cbc:ID>"
        f'<cbc:{quantity}Quantity unitCode="NIU">2.000000</cbc:{quantity}Quantity>'
        "<cbc:LineExtensionAmount>1234567.00</cbc:LineExtensionAmount>"
        f"{build_tax('TaxTotal', '01', '19.00', '1234567.00', '234567.73')}"
        "<cac:Item><cbc:Description>Servicio de prueba</cbc:Description></cac:Item>"
        f"<cac:Price><cbc:PriceAmount>617283.50</cbc:PriceAmount></cac:Price></cac:{kind}Line>"
        for number in range(1, line_total + 1)
    )
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><{kind} xmlns="{UBL}{kind}-2" {NAMESPACE_DECLARATIONS}>{DECOY}'
        "<cbc:ID>FE123</cbc:ID><cbc:UUID>abc123</cbc:UUID><cbc:IssueDate>2026-03-05</cbc:IssueDate>"
        "<cbc:DocumentCurrencyCode>COP</cbc:DocumentCurrencyCode>"
        f"{build_party('AccountingSupplierParty', 'Ejemplo Ficticio SAS', '999999999', '7')}"
        f"{build_party('AccountingCustomerParty', 'Cliente Inventado', '888888888', '1')}"
        "<cac:PaymentMeans><cbc:PaymentDueDate>2026-04-04</cbc:PaymentDueDate></cac:PaymentMeans>"
        f"{build_tax('TaxTotal', '01', '19.00', '1234567.00', '234567.73')}{extra}"
        f"<cac:{monetary}><cbc:LineExtensionAmount>1234567.00</cbc:LineExtensionAmount>"
        f"<cbc:PayableAmount>1469134.73</cbc:PayableAmount></cac:{monetary}>{lines}</{kind}>"
    ).encode()


def build_attached(inner: bytes) -> bytes:
    """Wrap a document inside an AttachedDocument as CDATA."""
    return (
        f'<AttachedDocument xmlns="{UBL}AttachedDocument-2" {NAMESPACE_DECLARATIONS}><cbc:ID>9</cbc:ID>'
        "<cac:Attachment><cac:ExternalReference><cbc:Description>"
        f"<![CDATA[{inner.decode()}]]></cbc:Description></cac:ExternalReference></cac:Attachment>"
        "</AttachedDocument>"
    ).encode()


def read_valid(data: bytes):
    """Read a document and check it against the contract."""
    reading = read_invoice_xml(data)
    assert list_contract_errors(reading.extraction) == []
    return reading


def test_reads_invoice_ignoring_decoy_extension():
    reading = read_valid(build_document())
    extraction = reading.extraction
    assert extraction["issuer"] == {"name": "Ejemplo Ficticio SAS", "tax_id": "999999999-7"}
    assert (reading.cufe, reading.issuer_nit, reading.receiver_nit) == ("abc123", "999999999-7", "888888888-1")
    assert extraction["header"]["due_date"] == "2026-04-04"
    assert extraction["header_taxes"][0]["rate"] == "19"
    line = extraction["lines"][0]
    assert (line["quantity"], line["unit"], line["line_total"]) == ("2", "NIU", None)
    assert extraction["field_states"] == {"/lines/0/line_total": "not_supported"}
    assert extraction["totals"]["tax_total"] == "234567.73"


@pytest.mark.parametrize("kind, family", [("CreditNote", "credit_note"), ("DebitNote", "debit_note")])
def test_reads_notes(kind, family):
    extraction = read_valid(build_document(kind)).extraction
    assert extraction["family"] == family
    assert extraction["lines"][0]["quantity"] == "2"
    assert extraction["totals"]["grand_total"] == "1469134.73"


def test_reads_attached_document_with_cdata():
    reading = read_valid(build_attached(build_document("CreditNote")))
    assert reading.document_kind == "CreditNote"
    assert reading.extraction["header"]["number"] == "FE123"


def test_reads_withholdings_apart_and_several_lines():
    extra = build_tax("WithholdingTaxTotal", "06", "2.50", "1234567.00", "30864.18")
    extra += build_tax("WithholdingTaxTotal", "07", "0.966", "1234567.00", "11925.92")
    extra += build_tax("TaxTotal", "04", "0.00", "1234567.00", "0.00")
    reading = read_valid(build_document(line_total=30, extra=extra))
    taxes = reading.extraction["header_taxes"]
    assert [tax["code"] for tax in taxes] == ["IVA", "INC", "RET_FUENTE", "RET_ICA"]
    assert [tax["is_withholding"] for tax in taxes] == [False, False, True, True]
    assert reading.extraction["totals"]["withholding_total"] == "42790.10"
    assert reading.extraction["totals"]["tax_total"] == "234567.73"
    assert len(reading.extraction["lines"]) == 30
    assert len(reading.extraction["lines"][0]["taxes"]) == 1


@pytest.mark.parametrize("kind", ["ApplicationResponse", "NominaIndividual", "NominaIndividualDeAjuste"])
def test_rejects_other_kinds_without_content(kind):
    # The document is cut after the root: rejection must happen before the rest is parsed.
    data = f'<{kind} xmlns="dian:fictional"><Trabajador Nombre="Persona Secreta"/><<<'.encode()
    for payload in (data, build_attached(data)):
        with pytest.raises(UnsupportedDocumentError) as caught:
            read_invoice_xml(payload)
        assert caught.value.document_kind == kind
        assert caught.value.args == (kind,)
        assert caught.value.__cause__ is None


@pytest.mark.parametrize("encoding", ["utf-8", "utf-16"])
def test_rejects_doctype(encoding):
    text = f'<?xml version="1.0"?><!DOCTYPE Invoice [<!ENTITY a "aaaa">]><Invoice xmlns="{UBL}Invoice-2">&a;</Invoice>'
    with pytest.raises(UnsafeDocumentError):
        read_invoice_xml(text.encode(encoding))


def test_rejects_deep_and_malformed_documents():
    with pytest.raises(UnsafeDocumentError):
        read_invoice_xml(f'<Invoice xmlns="{UBL}Invoice-2">{"<a>" * 100}{"</a>" * 100}</Invoice>'.encode())
    with pytest.raises(InvalidDocumentError):
        read_invoice_xml(b"<not xml")


def write_package(path, members):
    """Write a ZIP with the given members."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in members.items():
            archive.writestr(name, content)
    return path


def test_reads_package_and_enforces_limits(tmp_path):
    good = write_package(tmp_path / "good.zip", {"a.pdf": b"%PDF", "a.XML": build_document()})
    reading = read_invoice_package(good)
    assert list_contract_errors(reading.extraction) == []
    assert "expected_one_pdf" not in reading.warnings
    oversized = write_package(tmp_path / "big.zip", {"a.xml": b" " * (11 * 1024 * 1024)})
    crowded = write_package(tmp_path / "many.zip", {f"{number}.pdf": b"x" for number in range(11)})
    for path in (oversized, crowded):
        with pytest.raises(UnsafeDocumentError):
            read_invoice_package(path)
    (tmp_path / "broken.zip").write_bytes(b"nothing")
    with pytest.raises(InvalidDocumentError):
        read_invoice_package(tmp_path / "broken.zip")


@pytest.mark.parametrize(
    "amounts, dates",
    [
        ("1.234.567,00 234.567,73 617.283,50 1.469.134,73 19% 2", "05/03/2026 4 de abril de 2026"),
        ("1,234,567.00 234,567.73 617,283.50 1,469,134.73 19.00 % 2.00", "2026-03-05 April 4, 2026"),
    ],
)
def test_filters_values_not_printed(amounts, dates):
    extraction = read_valid(build_document(line_total=2)).extraction
    original = json.dumps(extraction)
    page_text = f"EJEMPLO FICTICIO SAS NIT 999.999.999 - 7 Factura FE-123 {dates} Servicio de\nprueba {amounts}"
    filtered, removed = filter_visible_fields(extraction, page_text)
    assert list_contract_errors(filtered) == []
    assert json.dumps(extraction) == original
    assert filtered["header"]["issue_date"] == "2026-03-05"
    assert filtered["header"]["due_date"] == "2026-04-04"
    assert filtered["header"]["number"] == "FE123"
    assert filtered["issuer"]["tax_id"] == "999999999-7"
    assert filtered["totals"]["grand_total"] == "1469134.73"
    assert filtered["lines"][1]["unit_price"] == "617283.50"
    assert filtered["lines"][1]["description"] == "Servicio de prueba"
    assert len(filtered["lines"]) == 2
    assert {"/header/currency", "/receiver/tax_id", "/receiver/name", "/lines/0/unit"} <= set(removed)
    assert filtered["receiver"] == {"name": None, "tax_id": None}


def test_filter_keeps_nit_without_check_digit_and_drops_date_digits():
    extraction = read_valid(build_document()).extraction
    filtered, removed = filter_visible_fields(extraction, "NIT 999999999 fecha 02/02/2026")
    assert filtered["issuer"]["tax_id"] == "999999999"
    assert "/lines/0/quantity" in removed
