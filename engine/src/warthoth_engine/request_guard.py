"""Checks made on every request before the application sees it."""

import hmac
import json
import logging

_LOGGER = logging.getLogger("warthoth_engine")


class RequestGuard:
    """Outermost ASGI layer: host, token, capacity, body size and silent internal errors."""

    def __init__(self, app, token: str, allowed_hosts: set[str], max_body_bytes: int, capacity: int) -> None:
        """Keep the rules; capacity counts the running request plus the waiting ones."""
        self._app, self._max_body_bytes, self._capacity = app, max_body_bytes, capacity
        self._authorization = f"Bearer {token}".encode("ascii")
        self._allowed_hosts = {host.encode("ascii") for host in allowed_hosts}
        self.active_count = 0

    async def __call__(self, scope, receive, send) -> None:
        """Refuse early; the body is read only for an authorised request with a free slot."""
        if scope["type"] == "lifespan":
            return await self._app(scope, receive, send)
        if scope["type"] != "http":
            return None
        headers = scope["headers"]
        hosts = [value.lower() for name, value in headers if name == b"host"]
        if len(hosts) != 1 or hosts[0] not in self._allowed_hosts:
            return await self._send_error(send, 400, "host_not_allowed")
        given = next((value for name, value in headers if name == b"authorization"), b"")
        if not hmac.compare_digest(given, self._authorization):
            return await self._send_error(send, 401, "unauthorized", (b"www-authenticate", b"Bearer"))
        if scope["method"] != "POST":
            return await self._run_application(scope, receive, send)
        length = next((value for name, value in headers if name == b"content-length"), b"")
        if length.isdigit() and int(length) > self._max_body_bytes:
            return await self._send_error(send, 413, "file_too_large")
        if self.active_count >= self._capacity:
            return await self._send_error(send, 503, "busy", (b"retry-after", b"5"))
        self.active_count += 1
        try:
            body = bytearray()
            while True:
                message = await receive()
                if message["type"] == "http.disconnect":
                    return None
                body += message.get("body", b"")
                if len(body) > self._max_body_bytes:
                    return await self._send_error(send, 413, "file_too_large")
                if not message.get("more_body"):
                    break
            replay = [{"type": "http.request", "body": bytes(body), "more_body": False}]
            del body

            async def receive_again():
                """Hand the buffered body over once."""
                return replay.pop() if replay else await receive()

            await self._run_application(scope, receive_again, send)
        finally:
            self.active_count -= 1

    async def _run_application(self, scope, receive, send) -> None:
        """Run the application; an internal error is logged by type only."""
        has_started = False

        async def track_send(message):
            """Remember whether an answer already began."""
            nonlocal has_started
            has_started = True
            await send(message)

        try:
            await self._app(scope, receive, track_send)
        except Exception as error:  # A traceback could carry document content.
            _LOGGER.error("request failed: %s", type(error).__name__)
            if not has_started:
                await self._send_error(send, 500, "internal_error")

    async def _send_error(self, send, status: int, code: str, *extra: tuple[bytes, bytes]) -> None:
        """Answer with a stable code and nothing else."""
        body = json.dumps({"error": {"code": code}}).encode("ascii")
        await send({"type": "http.response.start", "status": status, "headers": [
            (b"content-type", b"application/json"), (b"content-length", str(len(body)).encode("ascii")),
            (b"cache-control", b"no-store"), (b"connection", b"close"), *extra]})
        await send({"type": "http.response.body", "body": body})
