"""Private files of the App: database, original bytes and page images."""

import os
import shutil
import tempfile
from pathlib import Path


class DataDirectory:
    """Paths are built only from generated ids; directories are 700 and files 600."""

    def __init__(self, root: Path) -> None:
        """Create the directory tree and hold it for this process only."""
        self.root = root
        self._originals, self._pages = root / "originals", root / "pages"
        for directory in (root, self._originals, self._pages):
            directory.mkdir(mode=0o700, parents=True, exist_ok=True)
            directory.chmod(0o700)
        self.database_path = root / "warthoth-app.sqlite3"
        self._lock = os.open(root / "server.lock", os.O_WRONLY | os.O_CREAT, 0o600)
        if os.name == "posix":
            import fcntl

            try:
                fcntl.flock(self._lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                os.close(self._lock)
                raise RuntimeError("Another server is using this data directory.") from None

    def close(self) -> None:
        """Release the directory."""
        os.close(self._lock)

    def get_original_path(self, document_id: str) -> Path:
        """Path of the uploaded bytes."""
        return self._originals / document_id

    def get_page_path(self, document_id: str, number: int) -> Path:
        """Path of one page image, counted from 1."""
        return self._pages / document_id / f"{number}.png"

    def write_original(self, document_id: str, data: bytes) -> None:
        """Write the uploaded bytes atomically."""
        self._write_file(self.get_original_path(document_id), data)

    def write_pages(self, document_id: str, pages: list[bytes]) -> None:
        """Replace the page images of a document."""
        directory = self._pages / document_id
        shutil.rmtree(directory, ignore_errors=True)
        if pages:
            directory.mkdir(mode=0o700)
            for number, data in enumerate(pages, 1):
                self._write_file(self.get_page_path(document_id, number), data)

    def remove_document(self, document_id: str) -> None:
        """Remove the App's copy of a document."""
        self.get_original_path(document_id).unlink(missing_ok=True)
        shutil.rmtree(self._pages / document_id, ignore_errors=True)

    def remove_orphans(self, known_ids: set[str]) -> None:
        """Remove files left by an interrupted upload or delete."""
        for path in (*self._originals.iterdir(), *self._pages.iterdir()):
            if path.name not in known_ids:
                self.remove_document(path.name)
                path.unlink(missing_ok=True) if path.is_file() else shutil.rmtree(path, ignore_errors=True)

    def _write_file(self, path: Path, data: bytes) -> None:
        """Write through a private temporary file so readers never see a partial file."""
        handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=".tmp-")
        try:
            with os.fdopen(handle, "wb") as target:
                target.write(data)
                target.flush()
                os.fsync(target.fileno())
            os.replace(temporary, path)
        finally:
            Path(temporary).unlink(missing_ok=True)
