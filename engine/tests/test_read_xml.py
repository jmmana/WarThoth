from pathlib import Path

import pytest
from build_invented_xml import build_invented_xml
from PIL import Image

from warthoth_engine.extract_invoice import extract_invoice
from warthoth_engine.input_limits import InputLimits
from warthoth_engine.replay_reader import ReplayReader

UBL = "urn:oasis:names:specification:ubl:schema:xsd:"


def attach(inner: str) -> bytes:
    return (f'<AttachedDocument xmlns="{UBL}AttachedDocument-2" '
            f'xmlns:cac="{UBL}CommonAggregateComponents-2" xmlns:cbc="{UBL}CommonBasicComponents-2">'
            "<cac:Attachment><cac:ExternalReference><cbc:Description>"
            f"<![CDATA[{inner}]]></cbc:Description></cac:ExternalReference></cac:Attachment>"
            "</AttachedDocument>").encode("utf-8")


def extract(tmp_path: Path, data: bytes, **options) -> dict:
    path = tmp_path / "document.bin"
    path.write_bytes(data)
    return extract_invoice(path, None, **options)


@pytest.mark.parametrize("kind", ["Invoice", "CreditNote", "DebitNote"])
def test_xml_is_read_without_a_model(tmp_path, kind):
    result = extract(tmp_path, build_invented_xml(kind))
    assert (result["decision"], result["reasons"], result["failure"]) == ("accepted", [], None)
    metadata = result["metadata"]
    assert (metadata["source"], metadata["is_model_used"], metadata["model_id"]) == ("xml", False, None)
    assert result["raw_output"] is None and result["is_cut"] is None
    assert result["document"]["totals"]["grand_total"] == "119000.00"


def test_attached_document_and_boms_are_read(tmp_path):
    inner = build_invented_xml().decode("utf-8")
    assert extract(tmp_path, attach(inner))["decision"] == "accepted"
    assert extract(tmp_path, b"\xef\xbb\xbf" + inner.encode())["decision"] == "accepted"
    assert extract(tmp_path, inner.replace("UTF-8", "UTF-16").encode("utf-16"))["decision"] == "accepted"


def test_xml_checks_are_the_same(tmp_path):
    result = extract(tmp_path, build_invented_xml(payable="999.00"))
    assert result["decision"] == "needs_review"
    assert [reason["path"] for reason in result["reasons"]] == ["/totals/grand_total"]


@pytest.mark.parametrize(("valid", "invalid", "name"), [
    (b"2026-01-15", b"2026-02-31", "IssueDate"), (b"2026-01-15", b"15/01/2026", "IssueDate")])
def test_unreadable_values_need_review(tmp_path, valid, invalid, name):
    data = build_invented_xml()
    assert valid in data
    result = extract(tmp_path, data.replace(valid, invalid))
    assert result["decision"] == "needs_review"
    assert {"code": "value_not_normalized", "path": name} in result["reasons"]


def test_model_settings_do_not_change_an_xml_result(tmp_path):
    path = tmp_path / "a.xml"
    path.write_bytes(build_invented_xml())
    first, second = extract_invoice(path, None), extract_invoice(path, ReplayReader("{}"))
    assert first["metadata"]["settings_fingerprint"] == second["metadata"]["settings_fingerprint"]


@pytest.mark.parametrize("kind", ["ApplicationResponse", "NominaIndividual", "NominaIndividualDeAjuste", "html"])
def test_other_documents_fail(tmp_path, kind):
    failure = extract(tmp_path, f"<{kind}/>".encode())["failure"]
    assert (failure["stage"], failure["code"]) == ("input", "unsupported_document")


def hostile(tmp_path: Path) -> dict[str, str]:
    secret = tmp_path / "secret.txt"
    secret.write_text("SECRET-MARKER", encoding="utf-8")
    laughs = '<!DOCTYPE i [<!ENTITY a "ha"><!ENTITY b "&a;&a;&a;&a;&a;&a;&a;&a;">]>'
    return {"expansion": laughs, "file": f'<!DOCTYPE i [<!ENTITY a SYSTEM "file://{secret}">]>',
            "dtd": '<!DOCTYPE i SYSTEM "http://127.0.0.1:1/x.dtd">',
            "parameter": f'<!DOCTYPE i [<!ENTITY % p SYSTEM "file://{secret}"> %p;]>'}


@pytest.mark.parametrize("name", ["expansion", "file", "dtd", "parameter"])
def test_doctype_and_entities_are_refused(tmp_path, name):
    data = build_invented_xml(prolog=hostile(tmp_path)[name], description="&a;" if name != "dtd" else "x")
    wide = data.decode().replace("UTF-8", "UTF-16").encode("utf-16")
    for variant in (data, attach(data.decode()), wide):
        result = extract(tmp_path, variant)
        assert result["failure"]["code"] == "doctype_not_allowed"
        assert "SECRET-MARKER" not in str(result)


def test_undeclared_entity_is_malformed(tmp_path):
    assert extract(tmp_path, build_invented_xml(description="&a;"))["failure"]["code"] == "malformed_xml"


@pytest.mark.parametrize("data, limits, code", [
    (b"<Invoice", InputLimits(), "malformed_xml"),
    (b"<a>" + b" " * (10 * 1024 * 1024), InputLimits(), "xml_too_large"),
    (build_invented_xml(line_count=3), InputLimits(max_lines=2), "too_many_lines"),
    (build_invented_xml(), InputLimits(max_bytes=10), "file_too_large"),
    (b"PK\x03\x04zip", InputLimits(), "unsupported_format")])
def test_bad_or_large_input_fails(tmp_path, data, limits, code):
    result = extract(tmp_path, data, limits=limits)
    assert (result["decision"], result["failure"]["code"], result["document"]) == ("failed", code, None)


def test_image_without_reader_fails(tmp_path):
    path = tmp_path / "page.png"
    Image.new("RGB", (50, 50), "white").save(path)
    assert extract_invoice(path, None)["failure"]["code"] == "no_reader"
