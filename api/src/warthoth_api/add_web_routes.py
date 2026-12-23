"""Routes that serve the built web interface."""

from pathlib import Path

from fastapi import FastAPI, Response
from fastapi.responses import FileResponse

from .api_error import ApiError

_TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
          ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml", ".json": "application/json",
          ".png": "image/png", ".ico": "image/x-icon", ".woff2": "font/woff2", ".wasm": "application/wasm"}


def add_web_routes(app: FastAPI, web_directory: Path) -> None:
    """Serve built files; any other path outside /v1 gets index.html. Add these routes last."""
    root = web_directory.resolve()

    def locate_file(path: str) -> Path | None:
        """Return the built file of a path, never one outside the web directory or hidden."""
        if "\0" in path or any(part.startswith(".") for part in path.split("/")):
            return None
        try:
            target = (root / path).resolve()
            return target if target.is_relative_to(root) and target.is_file() else None
        except OSError:
            return None

    @app.api_route("/{path:path}", methods=["GET", "HEAD"])
    def read_web_file(path: str) -> Response:
        """Return a built file or the single page."""
        if path == "v1" or path.startswith("v1/"):
            raise ApiError(404, "not_found", "La ruta no existe.")
        target = locate_file(path) or locate_file("index.html")
        if target is None:
            raise ApiError(404, "web_not_built", "La interfaz no está construida.")
        return FileResponse(target, media_type=_TYPES.get(target.suffix, "application/octet-stream"),
                            headers={"cache-control": "no-cache"})
