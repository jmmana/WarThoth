import json

import pytest
from build_invented_xml import build_invented_xml

from warthoth_engine.extract_invoice import extract_invoice
from warthoth_engine.run_engine_command import run_engine_command
from warthoth_lab.standard.list_standard_errors import list_standard_errors

EXTENSION = ('<ext:UBLExtensions xmlns:ext="urn:oasis:names:specification:ubl:schema:xsd:CommonExtensionComponents-2">'
             '<ext:UBLExtension><ext:ExtensionContent><sts:DianExtensions xmlns:sts="dian:gov:co:facturaelectronica:Structures-2-1">'
             "<sts:InvoiceControl><sts:InvoiceAuthorization>99999999999999</sts:InvoiceAuthorization></sts:InvoiceControl>"
             "</sts:DianExtensions></ext:ExtensionContent></ext:UBLExtension></ext:UBLExtensions>")


def build_dian_xml(kind: str = "Invoice", currency: str = "COP") -> bytes:
    text = build_invented_xml(kind).decode()
    text = text.replace("<cbc:ID>TEST-1</cbc:ID>", f"{EXTENSION}<cbc:ProfileID>DIAN 2.1</cbc:ProfileID>"
                        "<cbc:ID>TEST-1</cbc:ID><cbc:UUID>abc123</cbc:UUID>", 1)
    return text.replace(">COP<", f">{currency}<").encode()


def run_command(tmp_path, data: bytes, *options: str) -> tuple[int, dict]:
    source, output = tmp_path / "a.xml", tmp_path / "a.json"
    source.write_bytes(data)
    return run_engine_command([str(source), "--output", str(output), *options]), json.loads(output.read_text())


@pytest.mark.parametrize("kind,fields", [
    ("Invoice", {"cufe": "abc123", "dian_resolution": "99999999999999"}), ("CreditNote", {"cude": "abc123"})])
def test_colombian_fields_come_from_the_xml(tmp_path, kind, fields):
    code, result = run_command(tmp_path, build_dian_xml(kind, "USD"))
    assert (code, result["invoice"]["country"], result["invoice"]["country_fields"]) == (0, "CO", fields)
    assert list_standard_errors(result["invoice"]) == []


def test_reasons_use_the_names_of_the_answer(tmp_path):
    code, result = run_command(tmp_path, build_invented_xml(payable="1.00"))
    assert code == 3 and [reason["path"] for reason in result["reasons"]] == ["/totals/total"]


def test_supplier_of_another_country_keeps_its_code_out_of_cufe(tmp_path):
    party = ("<cac:AccountingSupplierParty><cac:Party><cac:PostalAddress><cac:Country>"
             "<cbc:IdentificationCode>PE</cbc:IdentificationCode></cac:Country></cac:PostalAddress></cac:Party>"
             "</cac:AccountingSupplierParty>").encode()
    data = build_invented_xml().replace(b"<cbc:ID>TEST-1</cbc:ID>", b"<cbc:ID>TEST-1</cbc:ID><cbc:UUID>u</cbc:UUID>" + party, 1)
    _, result = run_command(tmp_path, data)
    assert (result["invoice"]["country"], result["invoice"]["country_fields"]) == ("PE", {})


def test_declared_country_changes_the_fingerprint_and_bad_codes_stop(tmp_path):
    source = tmp_path / "b.xml"
    source.write_bytes(build_invented_xml())
    prints = {extract_invoice(source, None, country=country)["metadata"]["settings_fingerprint"]
              for country in (None, "CO")}
    assert len(prints) == 2
    with pytest.raises(SystemExit):
        run_command(tmp_path, build_invented_xml(), "--country", "Colombia")


def test_failure_has_no_invoice(tmp_path):
    code, result = run_command(tmp_path, b"plain")
    assert (code, result["invoice"], result["failure"]["code"]) == (1, None, "unsupported_format")
