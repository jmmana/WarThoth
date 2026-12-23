"""Tiny fake Engine for the client tests: the bearer token selects the case of cases.json."""

import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

_FOLDER = Path(__file__).parent
_CASES = {case["token"]: case for case in json.loads((_FOLDER / "cases.json").read_bytes())}
_SAMPLE = (_FOLDER / "sample.xml").read_bytes()
_REQUEST_COUNTS: dict[str, int] = {}


class FakeEngineHandler(BaseHTTPRequestHandler):
    """Check the request as the Engine would and answer with the case."""

    protocol_version = "HTTP/1.1"  # Needed to answer "Expect: 100-continue".

    def log_message(self, *_arguments) -> None:
        """Stay silent."""

    def do_GET(self) -> None:
        """Serve the request counts or the health path."""
        if self.path == "/_counts":
            return self._send(200, _REQUEST_COUNTS)
        return self._answer("health", "/v1/health", b"")

    def do_POST(self) -> None:
        """Serve the extraction path."""
        body = self.rfile.read(int(self.headers.get("content-length", 0)))
        return self._answer("extract", "/v1/extractions", body)

    def _answer(self, operation: str, path: str, body: bytes) -> None:
        """Count the request, refuse a wrong one with status 418 and apply the case."""
        case = _CASES.get(self.headers.get("authorization", "").removeprefix("Bearer "))
        if case is None:
            return self._send(401, {"error": {"code": "unauthorized"}})
        _REQUEST_COUNTS[case["name"]] = _REQUEST_COUNTS.get(case["name"], 0) + 1
        port = self.server.server_address[1]
        is_right = (self.path == path and case["operation"] == operation
                    and self.headers.get("host") in (f"127.0.0.1:{port}", f"localhost:{port}"))
        if operation == "extract":
            country = case["country"]
            field = b'name="country"\r\n\r\n' + (country or "").encode() + b"\r\n--"
            is_right = (is_right and body.count(b"Content-Disposition:") == (2 if country else 1)
                        and (field in body) == bool(country) and b'name="file"' in body
                        and b"\r\n\r\n" + _SAMPLE + b"\r\n--" in body)
        if not is_right:
            return self._send(418, {"error": {"code": "wrong_test_request"}})
        response = case["response"]
        if response["close_without_answer"]:
            self.close_connection = True
            return None
        time.sleep(response["delay_seconds"])
        return self._send(response["status"], response["body"], response["headers"])

    def _send(self, status: int, body, headers: dict | None = None) -> None:
        """Send a JSON value, or a string as it is."""
        data = (body if isinstance(body, str) else json.dumps(body)).encode("utf-8")
        try:
            self.send_response(status)
            for name, value in (headers or {}).items():
                self.send_header(name, value)
            self.send_header("content-length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except OSError:  # The client gave up waiting.
            self.close_connection = True


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 0), FakeEngineHandler)
    server.handle_error = lambda *_: None
    print(server.server_address[1], flush=True)
    server.serve_forever()
