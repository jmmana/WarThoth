import pytest
from conftest import BEARER, TOKEN

WRITE = {"x-warthoth-request": "1"}


def test_code_opens_one_session_and_writes_need_the_header(make_client, caplog):
    client = make_client(headers={})
    code = client.sessions.start_code
    for path in ("/v1/health", "/v1/documents", "/v1/export", "/v1/none", "/v1"):
        assert client.get(path).status_code == 401
    assert client.post("/v1/session", json={"code": "wrong"}).status_code == 401
    opened = client.post("/v1/session", json={"code": code})
    assert opened.status_code == 204
    cookie = opened.headers["set-cookie"]
    assert "HttpOnly" in cookie and "SameSite=strict" in cookie
    assert client.post("/v1/session", json={"code": code}).status_code == 401
    assert client.get("/v1/health").json()["reader"] == {"is_available": False, "name": None}
    files = {"file": ("a", b"data")}
    assert client.post("/v1/documents", files=files).json()["error"]["code"] == "request_header_missing"
    foreign = WRITE | {"origin": "http://evil.example"}
    assert client.post("/v1/documents", files=files, headers=foreign).status_code == 403
    own = WRITE | {"origin": "http://127.0.0.1:8766"}
    assert client.post("/v1/documents", files=files, headers=own).status_code == 202
    assert client.delete("/v1/session").status_code == 403
    assert client.delete("/v1/session", headers=WRITE).status_code == 204
    client.cookies.clear()
    assert client.get("/v1/health").status_code == 401
    assert code not in caplog.text and TOKEN not in caplog.text


def test_closed_session_cookie_is_refused(make_client):
    client = make_client(headers={})
    client.post("/v1/session", json={"code": client.sessions.start_code})
    value = client.cookies["warthoth_session"]
    client.delete("/v1/session", headers=WRITE)
    assert client.get("/v1/health", headers={"cookie": f"warthoth_session={value}"}).status_code == 401


@pytest.mark.parametrize("headers, status", [
    (BEARER, 200), ({"authorization": "Bearer no"}, 401), (BEARER | {"host": "evil.example"}, 400),
    (BEARER | {"host": "127.0.0.1"}, 400), (BEARER | {"host": "localhost:8766"}, 200)])
def test_token_and_host(make_client, headers, status):
    assert make_client(headers={}).get("/v1/health", headers=headers).status_code == status


def test_login_checks_origin_and_size(make_client):
    client = make_client(headers={})
    code = {"code": client.sessions.start_code}
    assert client.post("/v1/session", json=code, headers={"origin": "http://evil.example"}).status_code == 403
    assert client.post("/v1/session", json={"code": "x" * 5000}).status_code == 413


def test_web_files_headers_and_no_traversal(make_client):
    client = make_client(headers={})
    for path in ("/", "/start", "/some/route", "/%2e%2e/outside.txt", "/assets/%2e%2e/%2e%2e/outside.txt",
                 "/.secret", "//etc/passwd", "/assets/%00"):
        response = client.get(path)
        assert (response.status_code, response.text) == (200, "<title>invented</title>"), path
    script = client.get("/assets/a.js")
    assert script.headers["content-type"].startswith("text/javascript")
    policy = script.headers["content-security-policy"]
    assert "default-src 'self'" in policy and "frame-ancestors 'none'" in policy and "unsafe-eval" not in policy
    assert script.headers["x-content-type-options"] == "nosniff"
    assert script.headers["referrer-policy"] == "no-referrer"
    assert client.get("/v1/health", headers=BEARER).headers["cache-control"] == "no-store"
    assert client.get("/v1/none", headers=BEARER).status_code == 404
    assert client.get("/docs").text == "<title>invented</title>"
