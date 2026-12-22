"""Refusal of one request."""


class ApiError(Exception):
    """A stable error code with its HTTP status; the message never carries document content."""

    def __init__(self, status: int, code: str, message: str) -> None:
        """Keep the status, the code and a readable message."""
        super().__init__(message)
        self.status, self.code, self.message = status, code, message
