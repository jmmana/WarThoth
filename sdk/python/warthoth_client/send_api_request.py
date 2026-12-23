"""One HTTP exchange with the local API."""

import http.client
import json

from .read_api_token import read_api_token
from .warthoth_errors import RequestRefusedError, RequestTimeoutError, ServiceUnavailableError, WarThothError


def send_api_request(method: str, path: str, token: str | None, port: int, timeout: float,
                     body: bytes | None = None, content_type: str | None = None) -> dict:
    """Send once to 127.0.0.1 (no retry, redirect or proxy) and return the JSON object or raise."""
    headers = {"Authorization": f"Bearer {read_api_token(token)}"}
    if content_type:
        headers["Content-Type"] = content_type
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
    try:
        try:
            connection.request(method, path, body, headers)
        except (BrokenPipeError, ConnectionResetError):
            pass  # The Engine may refuse a large file before reading it; its answer can still be read.
        response = connection.getresponse()
        status, retry_after, data = response.status, response.headers.get("retry-after", ""), response.read()
    except TimeoutError:
        raise RequestTimeoutError("timeout") from None
    except (OSError, http.client.HTTPException):
        raise WarThothError("connection_failed") from None
    finally:
        connection.close()
    try:
        answer = json.loads(data)
    except ValueError:
        answer = None
    if status == 200 and isinstance(answer, dict):
        return answer
    error = answer.get("error") if isinstance(answer, dict) else None
    error = error if isinstance(error, dict) else {}
    kind = (ServiceUnavailableError if status == 503
            else RequestRefusedError if 400 <= status < 500 else WarThothError)
    code = error.get("code") or ("invalid_response" if status == 200 else "unexpected_status")
    raise kind(code, status, error.get("stage"), int(retry_after) if retry_after.isdigit() else None)
