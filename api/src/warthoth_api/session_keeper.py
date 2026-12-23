"""One-time start code and the sessions it opens."""

import hashlib
import hmac
import secrets
import threading


class SessionKeeper:
    """Sessions live in memory: a restart closes them and prints a new code."""

    def __init__(self) -> None:
        """Create the code of this start."""
        self.start_code: str | None = secrets.token_urlsafe(24)
        self._digests: set[bytes] = set()
        self._lock = threading.Lock()

    def open_session(self, code: str) -> str | None:
        """Exchange the code, once, for a new session value."""
        with self._lock:
            expected = self.start_code
            if expected is None or not hmac.compare_digest(code.encode("utf-8", "replace"), expected.encode()):
                return None
            self.start_code = None
            session = secrets.token_urlsafe(32)
            self._digests.add(hashlib.sha256(session.encode()).digest())
            return session

    def is_open(self, session: str) -> bool:
        """Tell whether the value belongs to an open session."""
        return hashlib.sha256(session.encode("utf-8", "replace")).digest() in self._digests

    def close_session(self, session: str) -> None:
        """Forget a session."""
        with self._lock:
            self._digests.discard(hashlib.sha256(session.encode("utf-8", "replace")).digest())
