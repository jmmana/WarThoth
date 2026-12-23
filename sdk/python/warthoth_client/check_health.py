"""GET /v1/health."""

from .send_api_request import send_api_request


def check_health(*, token: str | None = None, port: int = 8765, timeout: float = 5) -> dict:
    """Return status, engine_version and has_reader of the running Engine."""
    return send_api_request("GET", "/v1/health", token, port, timeout)
