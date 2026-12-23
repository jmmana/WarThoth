import csv
import io
import json

import pytest
from build_invented_xml import build_invented_xml
from conftest import upload


def revise(client, detail, change, expected=None, reason="corrección inventada"):
    document = json.loads(json.dumps(detail["revisions"][-1]["document"]))
    change(document)
    return client.post(f"/v1/documents/{detail['id']}/revisions", json={
        "expected_revision": expected or detail["revision"], "document": document, "reason": reason})


def decide(client, document_id, revision, decision="approved", reason=None):
    return client.post(f"/v1/documents/{document_id}/decisions",
                       json={"expected_revision": revision, "decision": decision, "reason": reason})


def test_revision_conflict_approval_and_export(make_client):
    client = make_client()
    detail = upload(client, build_invented_xml(payable="1.00"))
    base = f"/v1/documents/{detail['id']}"
    assert detail["status"] == "needs_review"
    assert client.get(f"{base}/export").json()["error"]["code"] == "not_approved"
    assert decide(client, detail["id"], 1).json()["error"]["code"] == "reason_required"

    empty = revise(client, detail, lambda d: d["header"].update(number=None)).json()
    assert (empty["revision"], empty["status"], empty["number"]) == (2, "needs_review", None)
    assert decide(client, detail["id"], 2, reason="x").json()["error"]["code"] == "has_blocking_reasons"
    wrong = revise(client, empty, lambda d: d.update(extra=1)).json()
    assert any(item["code"] == "contract_error" for item in wrong["revisions"][-1]["reasons"])
    assert decide(client, detail["id"], 3, reason="x").status_code == 422

    def fix(document):
        document.pop("extra")
        document["header"]["number"] = "=HYPERLINK(1)"
        document["issuer"]["name"] = "@malo"
        document["receiver"]["name"] = "-12.50"
        document["totals"]["grand_total"] = "119000.00"

    fixed = revise(client, wrong, fix).json()
    assert (fixed["revision"], fixed["status"], fixed["reason_count"]) == (4, "accepted", 0)
    assert fixed["revisions"][0]["document"] == detail["revisions"][0]["document"]
    stale = revise(client, detail, lambda d: None)
    assert (stale.status_code, stale.json()["error"]["code"]) == (409, "revision_conflict")
    assert decide(client, detail["id"], 3).status_code == 409

    approved = decide(client, detail["id"], 4)
    assert (approved.status_code, approved.json()["status"]) == (201, "approved")
    export = client.get(f"{base}/export")
    invoice = export.json()
    assert (invoice["number"], invoice["country"], invoice["totals"]["total"]) == ("=HYPERLINK(1)", "CO", "119000.00")
    table = client.get("/v1/export?format=csv").content
    assert table.startswith(b"\xef\xbb\xbf")
    row = next(csv.DictReader(io.StringIO(table.decode("utf-8-sig"))))
    assert (row["number"], row["issuer_name"], row["receiver_name"]) == ("'=HYPERLINK(1)", "'@malo", "-12.50")

    newer = revise(client, approved.json(), lambda d: None).json()
    assert newer["status"] == "accepted" and len(newer["decisions"]) == 1
    assert client.get(f"{base}/export").status_code == 409
    assert len(client.get("/v1/export").content.decode("utf-8-sig").splitlines()) == 1
    returned = decide(client, detail["id"], 5, "returned", "falta soporte").json()
    assert (returned["status"], returned["decisions"][-1]["reason"]) == ("returned", "falta soporte")
    assert client.delete(base).status_code == 204
    assert client.get("/v1/export?format=xlsx").status_code == 400


def test_warning_is_approved_with_a_reason(make_client):
    client = make_client()
    detail = upload(client, build_invented_xml(payable="1.00"))
    assert decide(client, detail["id"], 1, reason="revisado").json()["status"] == "approved"


@pytest.mark.parametrize("body", [
    b"not json", b"[]", b"[" * 100_000, b'{"a": NaN}', b'{"a": "\\ud800"}', b"{}",
    b'{"expected_revision": true, "document": {}, "reason": "x"}',
    b'{"expected_revision": 1, "document": [], "reason": "x"}',
    b'{"expected_revision": 1, "document": {}}'])
def test_bad_bodies(make_client, body):
    client = make_client()
    detail = upload(client, build_invented_xml())
    response = client.post(f"/v1/documents/{detail['id']}/revisions", content=body)
    assert response.status_code == 400, response.text
    assert client.post(f"/v1/documents/{detail['id']}/decisions", content=body).status_code in (400, 409)


@pytest.mark.parametrize("document", [{}, {"lines": "x", "totals": 3}, {"lines": [{"quantity": "1e999999999",
                                      "unit_price": "1e999999999", "taxable_base": "1"}]}])
def test_odd_documents_never_break_the_server(make_client, document):
    client = make_client()
    detail = upload(client, build_invented_xml())
    response = client.post(f"/v1/documents/{detail['id']}/revisions",
                           json={"expected_revision": 1, "document": document, "reason": "x"})
    assert response.status_code in (201, 400), response.text
    assert client.get(f"/v1/documents/{detail['id']}").status_code == 200
    assert decide(client, detail["id"], 2, reason="x").status_code in (409, 422)
