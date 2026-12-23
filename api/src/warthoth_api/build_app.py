"""Assembly of the App server."""

from contextlib import asynccontextmanager
from decimal import Decimal
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException
from warthoth_engine import __version__ as engine_version
from warthoth_engine.input_limits import InputLimits
from warthoth_engine.page_reader import PageReader

from .add_document_routes import add_document_routes
from .add_review_routes import add_review_routes
from .add_session_routes import add_session_routes
from .add_web_routes import add_web_routes
from .api_error import ApiError
from .app_guard import AppGuard
from .data_directory import DataDirectory
from .document_store import DocumentStore
from .queue_worker import QueueWorker
from .session_keeper import SessionKeeper

_MULTIPART_OVERHEAD = 65_536
_MAX_JSON_BYTES = 5_000_000


def build_app(data_directory: Path, web_directory: Path, reader: PageReader | None, token: str,
              sessions: SessionKeeper, port: int, tolerance: Decimal = Decimal(1),
              limits: InputLimits = InputLimits()) -> AppGuard:
    """Build the guarded application; the worker runs while the server does."""
    files = DataDirectory(data_directory)
    store = DocumentStore(files.database_path)
    files.remove_orphans(store.list_ids())
    worker = QueueWorker(store, files, reader, tolerance, limits)

    @asynccontextmanager
    async def run_lifespan(_app: FastAPI):
        """Start the worker and close everything at the end."""
        worker.start()
        try:
            yield
        finally:
            worker.stop()
            store.close()
            files.close()

    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, redirect_slashes=False, lifespan=run_lifespan)

    @app.exception_handler(ApiError)
    async def format_api_error(_request: Request, error: ApiError) -> JSONResponse:
        """Answer a refusal with its code."""
        return JSONResponse({"error": {"code": error.code, "message": error.message}}, error.status)

    @app.exception_handler(HTTPException)
    async def format_http_error(_request: Request, error: HTTPException) -> JSONResponse:
        """Keep framework details out of the answer."""
        code = {400: "invalid_request", 404: "not_found", 405: "method_not_allowed"}.get(error.status_code,
                                                                                         "request_refused")
        return JSONResponse({"error": {"code": code, "message": "Solicitud rechazada."}}, error.status_code)

    @app.get("/v1/health")
    def read_health() -> dict:
        """State of the service and of its reader."""
        return {"status": "ok", "engine_version": engine_version,
                "reader": {"is_available": reader is not None, "name": reader and reader.model_id}}

    add_session_routes(app, sessions)
    add_document_routes(app, store, files, worker, limits)
    add_review_routes(app, store, tolerance, limits)
    add_web_routes(app, web_directory)
    return AppGuard(app, sessions, token, {f"127.0.0.1:{port}", f"localhost:{port}"},
                    limits.max_bytes + _MULTIPART_OVERHEAD, _MAX_JSON_BYTES)
