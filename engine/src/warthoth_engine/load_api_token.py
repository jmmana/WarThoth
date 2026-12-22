"""Bearer token of the local API, kept in a user-only file."""

import os
import secrets
import stat
from pathlib import Path


def load_api_token(path: Path) -> str:
    """Return the saved token, creating it with mode 600 at first start; never print it."""
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        handle = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        pass
    else:
        with os.fdopen(handle, "w", encoding="ascii") as target:
            os.fchmod(target.fileno(), 0o600)
            target.write(secrets.token_urlsafe(32) + "\n")
    status = path.lstat()
    if not stat.S_ISREG(status.st_mode) or (os.name == "posix" and status.st_mode & 0o077):
        raise PermissionError("The token file must be a regular file readable by its owner only (mode 600).")
    token = path.read_text(encoding="ascii").strip()
    if len(token) < 32:
        raise ValueError("The token file holds no usable token; delete it to create a new one.")
    return token
