"""Display name of an upload."""


def sanitize_file_name(name: str | None) -> str:
    """Keep the last part of the client name, printable and short; it is never used as a path."""
    last = (name or "").replace("\\", "/").rsplit("/", 1)[-1]
    return "".join(char for char in last if char.isprintable()).strip()[:200] or "documento"
