"""Failure of one stage of the Engine."""


class EngineError(Exception):
    """A stable failure code for one stage; the message never carries document content."""

    def __init__(self, stage: str, code: str, message: str) -> None:
        """Keep the stage, the code and a readable message."""
        super().__init__(message)
        self.stage, self.code, self.message = stage, code, message
