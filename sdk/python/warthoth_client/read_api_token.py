"""Token of the local API."""

from pathlib import Path

from .warthoth_errors import WarThothError


def read_api_token(token: str | None = None) -> str:
    """Return the given token, or the one saved in ~/.warthoth/api-token."""
    if token is None:
        try:
            token = Path.home().joinpath(".warthoth", "api-token").read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            raise WarThothError("token_not_found") from None
    token = token.strip()
    if not token or not all("!" <= character <= "~" for character in token):
        raise WarThothError("token_invalid")
    return token
