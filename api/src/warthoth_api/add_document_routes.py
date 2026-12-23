"""Routes that upload, list, show, retry and delete documents."""

import hashlib
import uuid

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from starlette.datastructures import UploadFile
from warthoth_engine.input_limits import InputLimits

from .api_error import ApiError
from .sanitize_file_name import sanitize_file_name
from .data_directory import DataDirectory
from .document_store import DocumentStore
from .queue_worker import QueueWorker

_MAX_SEARCH = 100
_MAX_PAGE_SIZE = 100


def _parse_count(text: str, name: str) -> int:
    """Parse a positive whole number of a query or path."""
    if not (text.isascii() and text.isdigit() and len(text) <= 15):
        raise ApiError(400, "invalid_request", f"Valor no válido: {name}.")
    return int(text)


def add_document_routes(app: FastAPI, store: DocumentStore, files: DataDirectory, worker: QueueWorker,
                        limits: InputLimits) -> None:
    """Add the /v1/documents routes that do not review."""

    @app.post("/v1/documents")
    async def create_document(request: Request) -> JSONResponse:
        """Queue the single uploaded file, or answer with the document that has the same content."""
        async with request.form(max_files=1, max_fields=0) as form:
            upload = form.get("file")
            if not isinstance(upload, UploadFile) or len(form.multi_items()) != 1:
                raise ApiError(400, "one_file_required", "Se espera un solo campo file.")
            data, name = await upload.read(), sanitize_file_name(upload.filename)
        if not data:
            raise ApiError(422, "file_empty", "El archivo está vacío.")
        if len(data) > limits.max_bytes:
            raise ApiError(413, "file_too_large", "El archivo supera el tamaño permitido.")
        digest = hashlib.sha256(data).hexdigest()
        with store.lock:
            existing = store.find_by_hash(digest)
            if existing:
                return JSONResponse(store.get_summary(existing) | {"is_duplicate": True})
            document_id = uuid.uuid4().hex
            files.write_original(document_id, data)
            try:
                store.add_document(document_id, digest, name)
            except BaseException:
                files.remove_document(document_id)
                raise
            summary = store.get_summary(document_id)
        worker.wake()
        return JSONResponse(summary, 202)

    @app.get("/v1/documents")
    def list_documents(status: str = "", search: str = "", cursor: str = "", limit: str = "50") -> dict:
        """List summaries, newest first."""
        if len(search) > _MAX_SEARCH:
            raise ApiError(400, "search_too_long", "La búsqueda es demasiado larga.")
        size = min(max(_parse_count(limit, "limit"), 1), _MAX_PAGE_SIZE)
        return store.list_documents(status or None, search or None,
                                    _parse_count(cursor, "cursor") if cursor else None, size)

    @app.get("/v1/documents/{document_id}")
    def read_document(document_id: str) -> dict:
        """Show one document with its history."""
        return store.get_detail(document_id)

    @app.get("/v1/documents/{document_id}/pages/{number}")
    def read_page(document_id: str, number: str) -> Response:
        """Return one page image."""
        page = _parse_count(number, "page")
        with store.lock:
            if not 1 <= page <= store.get_summary(document_id)["page_count"]:
                raise ApiError(404, "not_found", "La página no existe.")
            data = files.get_page_path(document_id, page).read_bytes()
        return Response(data, media_type="image/png")

    @app.post("/v1/documents/{document_id}/retry")
    def retry_document(document_id: str) -> JSONResponse:
        """Queue a failed document again."""
        store.retry(document_id)
        worker.wake()
        return JSONResponse(store.get_summary(document_id), 202)

    @app.delete("/v1/documents/{document_id}")
    def delete_document(document_id: str) -> Response:
        """Delete the App's copy and its history."""
        with store.lock:
            store.delete(document_id)
            files.remove_document(document_id)
        return Response(status_code=204)
