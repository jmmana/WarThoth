import logging
import stat
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path

import pytest
from build_invented_xml import build_invented_xml
from PIL import Image

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient

from warthoth_engine.build_api_app import build_api_app
from warthoth_engine.input_limits import InputLimits
from warthoth_engine.load_api_token import load_api_token
from warthoth_engine.replay_reader import ReplayReader

TOKEN = "invented-token-" + "x" * 30
AUTHORIZATION = {"authorization": f"Bearer {TOKEN}"}


def build_client(reader=None, limits=InputLimits()) -> TestClient:
    return TestClient(build_api_app(reader, TOKEN, 8765, limits=limits), base_url="http://127.0.0.1:8765",
                      headers=AUTHORIZATION, raise_server_exceptions=False)


def post(client: TestClient, data: bytes, name: str = "a.xml", **options):
    return client.post("/v1/extractions", files={"file": (name, data)}, **options)


def list_temporary() -> set:
    return set(Path(tempfile.gettempdir()).glob("warthoth-*"))


def test_extraction_health_and_no_leftovers(caplog):
    before = list_temporary()
    with build_client() as client, caplog.at_level(logging.INFO, "warthoth_engine"):
        assert client.get("/v1/health").json()["status"] == "ok"
        response = post(client, build_invented_xml(), "../../secret-name.xml")
        assert (response.status_code, response.json()["decision"]) == (200, "accepted")
        assert post(client, build_invented_xml(payable="1.00")).json()["decision"] == "needs_review"
    assert list_temporary() == before
    for private in ("TEST-1", "secret-name", TOKEN, "119000"):
        assert private not in caplog.text


@pytest.mark.parametrize("headers, status", [
    ({"authorization": ""}, 401), ({"authorization": "Bearer no"}, 401),
    ({"host": "evil.example:8765"}, 400), ({"host": "127.0.0.1"}, 400), ({"host": "localhost:8765"}, 200)])
def test_token_and_host_are_required(headers, status):
    with build_client() as client:
        response = client.get("/v1/health", headers=headers)
    assert response.status_code == status
    assert "access-control-allow-origin" not in response.headers


def test_no_cors_and_no_documentation():
    with build_client() as client:
        preflight = client.options("/v1/extractions", headers={"origin": "http://evil.example"})
        assert preflight.status_code == 405
        assert not [name for name in preflight.headers if name.startswith("access-control")]
        assert [client.get(path).status_code for path in ("/docs", "/openapi.json")] == [404, 404]


@pytest.mark.parametrize("data, status, code", [
    (b"%PDF-1.7\nbroken", 422, "damaged_file"), (b"plain", 415, "unsupported_format"), (b"", 422, "file_empty"),
    (b"<ApplicationResponse/>", 415, "unsupported_document"),
    (b'<!DOCTYPE a SYSTEM "x"><a/>', 422, "doctype_not_allowed"), (b"x" * 2001, 413, "file_too_large"),
    (b"x" * 100_000, 413, "file_too_large")])
def test_invalid_files(data, status, code):
    with build_client(limits=InputLimits(max_bytes=2000)) as client:
        response = post(client, data)
    assert (response.status_code, response.json()["error"]["code"]) == (status, code)


def test_body_without_length_is_limited_while_reading():
    with build_client(limits=InputLimits(max_bytes=10)) as client:
        response = client.post("/v1/extractions", content=(b"x" * 10_000 for _ in range(20)))
    assert response.status_code == 413


@pytest.mark.parametrize("files", [
    [("file", ("a", b"1")), ("file", ("b", b"2"))], [("other", ("a", b"1"))]])
def test_exactly_one_file_is_required(files):
    with build_client() as client:
        assert client.post("/v1/extractions", files=files).status_code == 400


def test_internal_error_says_nothing(monkeypatch, caplog):
    def fail(*_):
        raise RuntimeError("PRIVATE-CONTENT")

    monkeypatch.setattr("warthoth_engine.build_api_app.extract_invoice", fail)
    before = list_temporary()
    with build_client() as client:
        response = post(client, b"data")
    assert (response.status_code, response.json()) == (500, {"error": {"code": "internal_error"}})
    assert "PRIVATE-CONTENT" not in caplog.text and list_temporary() == before


def test_full_queue_answers_busy_and_runs_one_at_a_time():
    release, running, most = threading.Event(), [], []

    class SlowReader(ReplayReader):
        def read_pages(self, images, prompt):
            running.append(None)
            most.append(len(running))
            release.wait(10)
            running.pop()
            return super().read_pages(images, prompt)

    buffer = BytesIO()
    Image.new("RGB", (50, 50), "white").save(buffer, "PNG")
    page = buffer.getvalue()
    with build_client(SlowReader("{}")) as client, ThreadPoolExecutor(6) as pool:
        guard = client.app
        waiting = [pool.submit(post, client, page) for _ in range(5)]
        for _ in range(1000):
            if guard.active_count == 5:
                break
            threading.Event().wait(0.01)
        assert post(client, page).status_code == 503
        release.set()
        assert [future.result().status_code for future in waiting] == [200] * 5
    assert max(most) == 1


def test_token_file_is_private_and_stable(tmp_path):
    path = tmp_path / "private" / "token"
    token = load_api_token(path)
    assert len(token) >= 32 and load_api_token(path) == token
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    path.chmod(0o644)
    with pytest.raises(PermissionError):
        load_api_token(path)


def post_with_fields(client: TestClient, fields: dict):
    return client.post("/v1/extractions", files={"file": ("a.xml", build_invented_xml())}, data=fields)


def test_country_is_optional_and_checked():
    with build_client() as client:
        plain = post(client, build_invented_xml()).json()
        assert set(plain) == {"decision", "reasons", "failure", "invoice", "metadata"}
        assert (plain["invoice"]["country"], plain["invoice"]["totals"]["total"]) == ("CO", "119000.00")
        assert "country_values" not in plain["metadata"]
        assert post_with_fields(client, {"country": "co"}).json()["decision"] == "accepted"
        other = post_with_fields(client, {"country": "MX"}).json()
        assert other["decision"] == "needs_review" and other["invoice"]["country_fields"] == {}
        assert other["reasons"] == [{"code": "country_mismatch", "path": "/country", "expected": "MX", "observed": "CO"}]
        refused = post_with_fields(client, {"country": "Colombia"})
        assert (refused.status_code, refused.json()["error"]["code"]) == (400, "invalid_country")
        assert post_with_fields(client, {"other": "x"}).status_code == 400
        as_file = client.post("/v1/extractions", files=[("file", ("a", b"x")), ("country", ("b", b"CO"))])
        assert as_file.status_code == 400
