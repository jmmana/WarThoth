import io
import zipfile

import pytest
from build_invented_xml import build_invented_xml

from warthoth_engine.extract_invoice import extract_invoice


def pack(members: dict[str, bytes]) -> bytes:
    target = io.BytesIO()
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in members.items():
            archive.writestr(name, data)
    return target.getvalue()


def extract(tmp_path, data: bytes) -> dict:
    path = tmp_path / "document.bin"
    path.write_bytes(data)
    return extract_invoice(path, None)


def test_xml_and_pdf_are_read(tmp_path):
    members = {"fv.xml": build_invented_xml(), "fv.pdf": b"%PDF-1.7", "__MACOSX/._fv.xml": b"x"}
    result = extract(tmp_path, pack(members))
    assert (result["decision"], result["failure"]) == ("accepted", None)
    metadata = result["metadata"]
    assert (metadata["source"], metadata["container"], metadata["pdf_name"]) == ("xml", "zip", "fv.pdf")


def test_several_pdfs_need_review(tmp_path):
    result = extract(tmp_path, pack({"a.xml": build_invented_xml(), "a.pdf": b"%PDF", "b.pdf": b"%PDF"}))
    assert (result["decision"], result["metadata"]["pdf_name"]) == ("needs_review", None)
    assert result["reasons"] == [{"code": "several_pdfs"}]


def encrypted() -> bytes:
    data = bytearray(pack({"a.xml": build_invented_xml()}))
    for signature, offset in ((b"PK\x03\x04", 6), (b"PK\x01\x02", 8)):
        data[data.index(signature) + offset] |= 1
    return bytes(data)


XML = build_invented_xml()


@pytest.mark.parametrize(("data", "code"), [
    (pack({"a.xml": XML, "b.xml": XML}), "several_xml"),
    (pack({"a.pdf": b"%PDF"}), "zip_without_xml"),
    (pack({"a.xml": XML, "in.zip": pack({"a.xml": XML})}), "nested_zip"),
    (pack({"a.xml": XML, "renamed.bin": pack({"a.xml": XML})}), "nested_zip"),
    (pack({"../a.xml": XML}), "unsafe_path"),
    (pack({"/a.xml": XML}), "unsafe_path"),
    (pack({f"{number}.txt": b"x" for number in range(11)}), "too_many_entries"),
    (pack({"a.xml": XML, "big.bin": bytes(51 * 1024 * 1024)}), "zip_too_large"),
    (encrypted(), "zip_encrypted")])
def test_unsafe_or_ambiguous_zip_fails(tmp_path, data, code):
    result = extract(tmp_path, data)
    assert (result["decision"], result["failure"]["code"], result["document"]) == ("failed", code, None)
