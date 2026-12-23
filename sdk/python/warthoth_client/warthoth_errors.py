"""Errors raised by the client; none carries the token or document content."""


class WarThothError(Exception):
    """Any failure of a call: stable code, HTTP status, Engine stage and seconds to wait."""

    def __init__(self, code: str, status: int | None = None, stage: str | None = None,
                 retry_after: int | None = None) -> None:
        """Keep what the caller needs to decide."""
        super().__init__(f"{code} (status {status})" if status else code)
        self.code, self.status, self.stage, self.retry_after = code, status, stage, retry_after


class RequestRefusedError(WarThothError):
    """4xx: the request or the file is not accepted."""


class ServiceUnavailableError(WarThothError):
    """503: busy or without a model."""


class RequestTimeoutError(WarThothError):
    """No answer in time; the Engine may still be working."""
