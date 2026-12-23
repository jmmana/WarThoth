"""A DIAN ZIP through the App server, with invented data."""

import zipfile
from io import BytesIO

from build_invented_xml import build_invented_xml
from PIL import Image
from warthoth_engine.input_limits import InputLimits

CUFE = "0" * 96


def build_pdf(page_count: int = 1) -> bytes:
    buffer, page = BytesIO(), Image.new("RGB", (60, 80), "white")
    page.save(buffer, "PDF", save_all=True, append_images=[page] * (page_count - 1))
    return buffer.getvalue()


def build_xml() -> bytes:
    identity = b"<cbc:ID>TEST-1</cbc:ID>"
    return build_invented_xml().replace(identity, identity + b"<cbc:UUID>" + CUFE.encode() + b"</cbc:UUID>")


def pack(members: dict[str, bytes]) -> bytes:
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, content in members.items():
            archive.writestr(name, content)
    return buffer.getvalue()


def send(client, members: dict[str, bytes]) -> dict:
    from conftest import upload

    return upload(client, pack(members), "factura.zip")


def test_zip_shows_the_pdf_pages_and_the_cufe(make_client):
    client = make_client()
    detail = send(client, {"fv.xml": build_xml(), "fv.pdf": build_pdf(2), "__MACOSX/fv.pdf": b"x"})
    assert (detail["source"], detail["page_count"]) == ("xml", 2)
    metadata = detail["metadata"]
    assert (metadata["container"], metadata["pdf_name"]) == ("zip", "fv.pdf")
    assert metadata["cufe"] == CUFE
    page = client.get(f"/v1/documents/{detail['id']}/pages/2")
    assert page.status_code == 200 and page.content.startswith(b"\x89PNG")


def test_zip_with_several_pdfs_shows_all_or_none(make_client):
    members = {"a.xml": build_xml(), "a.pdf": build_pdf(), "b.pdf": build_pdf()}
    assert send(make_client(), members)["page_count"] == 2
    limited = make_client(limits=InputLimits(max_pages=1), data="limited")
    assert send(limited, members)["page_count"] == 0


def test_zip_with_a_bad_pdf_or_refused(make_client):
    client = make_client()
    broken = send(client, {"a.xml": build_xml(), "a.pdf": b"%PDF-1.7\nbroken"})
    assert (broken["source"], broken["page_count"], broken["failure"]) == ("xml", 0, None)
    refused = send(client, {"../a.xml": build_xml(), "a.pdf": build_pdf()})
    assert (refused["status"], refused["source"], refused["page_count"]) == ("failed", None, 0)


def test_several_pdfs_stays_after_a_correction(make_client):
    client = make_client()
    detail = send(client, {"a.xml": build_xml(), "a.pdf": build_pdf(), "b.pdf": build_pdf()})
    revision = {"expected_revision": 1, "reason": "Prueba", "document": detail["revisions"][-1]["document"]}
    corrected = client.post(f"/v1/documents/{detail['id']}/revisions", json=revision).json()
    assert [item["code"] for item in corrected["revisions"][-1]["reasons"]].count("several_pdfs") == 1
    assert corrected["status"] == "needs_review"
