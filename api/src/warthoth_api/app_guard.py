"""Checks made on every request before the application sees it."""

import hmac
import json
import logging

from .session_keeper import SessionKeeper

_LOGGER = logging.getLogger("warthoth_api")
_SESSION_BYTES = 1_024
_WRITERS = 4
# WarUI templates carry style attributes; style elements and external sources stay refused.
_POLICY = ("default-src 'self'; script-src 'self'; style-src 'self'; style-src-attr 'unsafe-inline'; "
           "img-src 'self'; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; "
           "form-action 'self'; frame-ancestors 'none'")
_HEADERS = [(b"content-security-policy", _POLICY.encode()), (b"x-content-type-options", b"nosniff"),
            (b"referrer-policy", b"no-referrer"), (b"x-frame-options", b"DENY"),
            (b"cross-origin-resource-policy", b"same-origin")]


class AppGuard:
    """Outermost ASGI layer: host, session, request forgery, body size, headers and silent errors."""

    def __init__(self, app, sessions: SessionKeeper, token: str, allowed_hosts: set[str], max_upload_bytes: int,
                 max_json_bytes: int) -> None:
        """Keep the rules."""
        self._app, self._sessions = app, sessions
        self._authorization = f"Bearer {token}".encode("ascii")
        self._allowed_hosts = {host.encode("ascii") for host in allowed_hosts}
        self._max_upload_bytes, self._max_json_bytes = max_upload_bytes, max_json_bytes
        self._active_writes = 0

    async def __call__(self, scope, receive, send) -> None:
        """Refuse early; a body is read only for an allowed request."""
        if scope["type"] == "lifespan":
            return await self._app(scope, receive, send)
        if scope["type"] != "http":
            return None
        path, method, headers = scope["path"], scope["method"], scope["headers"]
        is_api = path == "/v1" or path.startswith("/v1/")
        extra = _HEADERS + ([(b"cache-control", b"no-store")] if is_api else [])

        async def send_guarded(message):
            """Add the security headers to every answer."""
            if message["type"] == "http.response.start":
                names = {name for name, _ in extra}
                kept = [pair for pair in message.get("headers", []) if pair[0].lower() not in names]
                message = {**message, "headers": kept + extra}
            await send(message)

        hosts = [value.lower() for name, value in headers if name == b"host"]
        if len(hosts) != 1 or hosts[0] not in self._allowed_hosts:
            return await self._send_error(send_guarded, 400, "host_not_allowed", "Host no permitido.")
        is_write = method not in ("GET", "HEAD", "OPTIONS")
        if is_write:
            origins = [value for name, value in headers if name == b"origin"]
            if any(origin.lower() != b"http://" + hosts[0] for origin in origins):
                return await self._send_error(send_guarded, 403, "origin_not_allowed", "Origen no permitido.")
        is_login = path == "/v1/session" and method == "POST"
        if is_api and not is_login:
            given = next((value for name, value in headers if name == b"authorization"), b"")
            if not hmac.compare_digest(given, self._authorization):
                if not self._has_session(headers):
                    return await self._send_error(send_guarded, 401, "unauthorized", "Falta una sesión válida.")
                if is_write and (b"x-warthoth-request", b"1") not in headers:
                    return await self._send_error(send_guarded, 403, "request_header_missing",
                                                  "Falta la cabecera X-WarThoth-Request.")
        if not is_write:
            return await self._run_application(scope, receive, send_guarded)
        limit = (_SESSION_BYTES if is_login else
                 self._max_upload_bytes if path == "/v1/documents" else self._max_json_bytes)
        too_large = (413, "file_too_large" if path == "/v1/documents" else "body_too_large",
                     "La solicitud supera el tamaño permitido.")
        length = next((value for name, value in headers if name == b"content-length"), b"")
        if length.isdigit() and int(length) > limit:
            return await self._send_error(send_guarded, *too_large)
        if self._active_writes >= _WRITERS:
            return await self._send_error(send_guarded, 503, "busy", "Servidor ocupado; repita en unos segundos.")
        self._active_writes += 1
        try:
            body = bytearray()
            while True:
                message = await receive()
                if message["type"] == "http.disconnect":
                    return None
                body += message.get("body", b"")
                if len(body) > limit:
                    return await self._send_error(send_guarded, *too_large)
                if not message.get("more_body"):
                    break
            replay = [{"type": "http.request", "body": bytes(body), "more_body": False}]
            del body

            async def receive_again():
                """Hand the buffered body over once."""
                return replay.pop() if replay else await receive()

            await self._run_application(scope, receive_again, send_guarded)
        finally:
            self._active_writes -= 1

    def _has_session(self, headers) -> bool:
        """Tell whether the session cookie is open."""
        for name, value in headers:
            if name == b"cookie":
                for part in value.decode("latin-1").split(";"):
                    key, _, content = part.strip().partition("=")
                    if key == "warthoth_session" and self._sessions.is_open(content):
                        return True
        return False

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
                await self._send_error(send, 500, "internal_error", "Error interno.")

    async def _send_error(self, send, status: int, code: str, message: str) -> None:
        """Answer with the error shape of the contract."""
        body = json.dumps({"error": {"code": code, "message": message}}).encode("ascii")
        await send({"type": "http.response.start", "status": status, "headers": [
            (b"content-type", b"application/json"), (b"content-length", str(len(body)).encode("ascii")),
            (b"connection", b"close")]})
        await send({"type": "http.response.body", "body": body})
