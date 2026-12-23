import stat
import threading

import pytest
from build_invented_xml import build_invented_xml
from conftest import build_image, upload, wait_done
from warthoth_engine.input_limits import InputLimits
from warthoth_engine.replay_reader import ReplayReader


def test_xml_image_damaged_duplicate_list_and_delete(make_client, tmp_path):
    client = make_client(ReplayReader(make_client.answer))
    xml = upload(client, build_invented_xml(), "../../secreto.xml")
    assert (xml["status"], xml["source"], xml["page_count"], xml["revision"]) == ("accepted", "xml", 0, 1)
    assert (xml["file_name"], xml["number"], xml["grand_total"]) == ("secreto.xml", "TEST-1", "119000.00")
    assert xml["revisions"][0]["author"] == "engine" and xml["failure"] is None and xml["metadata"]
    again = client.post("/v1/documents", files={"file": ("b.xml", build_invented_xml())})
    assert (again.status_code, again.json()["id"], again.json()["is_duplicate"]) == (200, xml["id"], True)

    image = upload(client, build_image(), "Página.png")
    assert (image["source"], image["page_count"], image["status"]) == ("pages", 1, "accepted")
    page = client.get(f"/v1/documents/{image['id']}/pages/1")
    assert page.headers["content-type"] == "image/png" and page.content.startswith(b"\x89PNG")
    for number in ("0", "2", "x"):
        assert client.get(f"/v1/documents/{image['id']}/pages/{number}").status_code in (400, 404)
    assert client.get(f"/v1/documents/{xml['id']}/pages/1").status_code == 404

    broken = upload(client, b"%PDF-1.7\nbroken", "c.pdf")
    assert (broken["status"], broken["failure"]["code"], broken["revision"]) == ("failed", "damaged_file", 0)

    listed = client.get("/v1/documents").json()
    assert [item["id"] for item in listed["items"]] == [broken["id"], image["id"], xml["id"]]
    assert (listed["counts"]["accepted"], listed["counts"]["failed"], listed["next_cursor"]) == (2, 1, None)
    first = client.get("/v1/documents?limit=2").json()
    second = client.get(f"/v1/documents?limit=2&cursor={first['next_cursor']}").json()
    assert [item["id"] for item in second["items"]] == [xml["id"]]
    assert len(client.get("/v1/documents?status=failed").json()["items"]) == 1
    assert [item["id"] for item in client.get("/v1/documents?search=PÁGINA").json()["items"]] == [image["id"]]
    assert client.get("/v1/documents?search=%25").json()["items"] == []
    assert client.get("/v1/documents?search=' OR 1=1 --").json()["items"] == []
    assert client.get("/v1/documents?search=" + "x" * 101).status_code == 400
    assert client.get("/v1/documents?cursor=abc").status_code == 400

    data = tmp_path / "data"
    for path in (data, *data.rglob("*")):
        assert stat.S_IMODE(path.stat().st_mode) == (0o700 if path.is_dir() else 0o600), path
    assert client.delete(f"/v1/documents/{image['id']}").status_code == 204
    assert client.get(f"/v1/documents/{image['id']}").status_code == 404
    assert client.delete(f"/v1/documents/{image['id']}").status_code == 404
    assert not (data / "originals" / image["id"]).exists() and not (data / "pages" / image["id"]).exists()
    assert client.get("/v1/documents/..%2F..%2Fx").status_code == 404


def test_retry_only_a_failed_document(make_client):
    client = make_client()
    failed = upload(client, build_image())
    assert (failed["failure"]["code"], failed["page_count"]) == ("no_reader", 1)
    assert client.post(f"/v1/documents/{failed['id']}/retry").status_code == 202
    assert wait_done(client, failed["id"])["status"] == "failed"
    xml = upload(client, build_invented_xml())
    assert client.post(f"/v1/documents/{xml['id']}/retry").json()["error"]["code"] == "not_failed"
    assert client.post("/v1/documents/none/retry").status_code == 404


@pytest.mark.parametrize("files", [
    [("file", ("a", b"1")), ("file", ("b", b"2"))], [("other", ("a", b"1"))]])
def test_exactly_one_file(make_client, files):
    assert make_client().post("/v1/documents", files=files).status_code == 400


def test_upload_limits(make_client):
    client = make_client(limits=InputLimits(max_bytes=2000))
    for data, status in ((b"", 422), (b"x" * 2001, 413), (b"x" * 100_000, 413)):
        assert client.post("/v1/documents", files={"file": ("a", data)}).status_code == status
    chunks = (b"x" * 10_000 for _ in range(20))
    assert client.post("/v1/documents", content=chunks).status_code == 413
    large = client.post("/v1/documents/x/revisions", content=b"x" * 5_000_001)
    assert large.json()["error"]["code"] == "body_too_large"


def test_restart_requeues_and_one_failure_does_not_stop_the_queue(make_client, monkeypatch):
    release, started = threading.Event(), threading.Event()

    class SlowReader(ReplayReader):
        def read_pages(self, images, prompt):
            started.set()
            release.wait(30)
            return super().read_pages(images, prompt)

    first = make_client(SlowReader(make_client.answer))
    document_id = first.post("/v1/documents", files={"file": ("a.png", build_image())}).json()["id"]
    waiting = first.post("/v1/documents", files={"file": ("b.xml", build_invented_xml())}).json()["id"]
    assert started.wait(5)
    assert first.get(f"/v1/documents/{document_id}").json()["status"] == "processing"
    assert first.post(f"/v1/documents/{document_id}/decisions",
                      json={"expected_revision": 1, "decision": "approved"}).status_code == 409
    with pytest.raises(RuntimeError):
        make_client()  # The directory belongs to one server.
    # A killed server: its database keeps the item in process.
    copy = first.get(f"/v1/documents/{document_id}").json()
    assert copy["status"] == "processing"
    monkeypatch.setattr("warthoth_api.queue_worker.QueueWorker.stop", lambda self: (self._stop.set(),
                                                                                    self._wake.set()))
    make_client.opened.remove(first)
    first.__exit__(None, None, None)
    second = make_client(ReplayReader(make_client.answer))
    release.set()
    assert wait_done(second, document_id)["status"] == "accepted"
    assert wait_done(second, waiting)["status"] == "accepted"

    def fail(*_):
        raise RuntimeError("PRIVATE")

    monkeypatch.setattr("warthoth_api.queue_worker.extract_invoice", fail)
    broken = upload(second, build_image("black"))
    assert (broken["failure"]["code"], broken["failure"]["message"]) == ("unexpected_error", "RuntimeError")
    monkeypatch.undo()
    assert upload(second, build_image("red"))["status"] == "accepted"
