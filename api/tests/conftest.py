"""Shared invented data for the App server tests."""

import json
import sys
import time
from io import BytesIO
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "engine" / "tests"))

from warthoth_api.build_app import build_app
from warthoth_api.session_keeper import SessionKeeper

TOKEN = "invented-token-" + "x" * 30
BEARER = {"authorization": f"Bearer {TOKEN}"}
INVENTED_ANSWER = {
    "family": "invoice",
    "header": {"number": "INV-999", "issue_date": "2026-01-15", "currency": "COP"},
    "issuer": {"name": "Proveedor Inventado", "tax_id": "999.999.999"},
    "receiver": {"name": "Cliente Inventado", "tax_id": "888.888.888"},
    "lines": [{"description": "Servicio", "quantity": "1", "unit_price": "1000", "taxable_base": "1000",
               "line_total": "1000", "taxes": []}],
    "header_taxes": [],
    "totals": {"subtotal": "1000", "grand_total": "1000"},
}


def build_image(color: str = "white") -> bytes:
    buffer = BytesIO()
    Image.new("RGB", (60, 80), color).save(buffer, "PNG")
    return buffer.getvalue()


def wait_done(client: TestClient, document_id: str) -> dict:
    for _ in range(500):
        detail = client.get(f"/v1/documents/{document_id}").json()
        if detail["status"] not in ("queued", "processing"):
            return detail
        time.sleep(0.01)
    raise AssertionError("not processed")


def upload(client: TestClient, data: bytes, name: str = "a.xml") -> dict:
    response = client.post("/v1/documents", files={"file": (name, data)})
    assert response.status_code == 202, response.text
    return wait_done(client, response.json()["id"])


@pytest.fixture
def make_client(tmp_path):
    """Open a client with the lifespan running; every one is closed at the end."""
    opened = []

    def build(reader=None, limits=None, headers=BEARER, data="data"):
        web = tmp_path / "web"
        (web / "assets").mkdir(parents=True, exist_ok=True)
        (web / "index.html").write_text("<title>invented</title>")
        (web / "assets" / "a.js").write_text("export {}")
        (web / ".secret").write_text("hidden")
        (tmp_path / "outside.txt").write_text("outside")
        options = {"limits": limits} if limits else {}
        sessions = SessionKeeper()
        app = build_app(tmp_path / data, web, reader, TOKEN, sessions, 8766, **options)
        client = TestClient(app, base_url="http://127.0.0.1:8766", headers=headers, raise_server_exceptions=False)
        client.__enter__()
        client.sessions = sessions
        opened.append(client)
        return client

    build.opened = opened
    build.answer = json.dumps(INVENTED_ANSWER)
    yield build
    for client in opened:
        client.__exit__(None, None, None)
