"""Local HTTP API over the single Engine operation."""

import asyncio
import logging
import tempfile
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from decimal import Decimal
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.datastructures import UploadFile
from starlette.exceptions import HTTPException
from warthoth_lab.standard.parse_country_code import parse_country_code

from . import __version__
from .build_public_result import build_public_result
from .extract_invoice import extract_invoice
from .input_limits import InputLimits
from .page_reader import PageReader
from .request_guard import RequestGuard

_LOGGER = logging.getLogger("warthoth_engine")
_WAITING_REQUESTS = 4
_MULTIPART_OVERHEAD = 65_536
_STATUS_BY_CODE = {"file_too_large": 413, "xml_too_large": 413, "too_many_pixels": 413, "too_many_pages": 413,
                   "too_many_lines": 413, "too_many_entries": 413, "zip_too_large": 413,
                   "unsupported_format": 415, "unsupported_document": 415}


def _build_answer(result: dict) -> JSONResponse:
    """Answer with the whole result, or for a failure with its code only."""
    failure = result["failure"]
    if failure is None:
        return JSONResponse(build_public_result(result), headers={"cache-control": "no-store"})
    if failure["stage"] == "model":
        status = 503
    elif failure["stage"] == "input":
        status = _STATUS_BY_CODE.get(failure["code"], 422)
    else:
        status = 500
    return JSONResponse({"decision": "failed", "error": failure}, status, headers={"cache-control": "no-store"})


def build_api_app(reader: PageReader | None, token: str, port: int, tolerance: Decimal = Decimal(1),
                  limits: InputLimits = InputLimits(), default_country: str | None = None) -> RequestGuard:
    """Build the guarded application; model runs happen one at a time on a single thread."""
    worker = ThreadPoolExecutor(max_workers=1)

    @asynccontextmanager
    async def run_lifespan(_app: FastAPI):
        """Finish the running extraction before the server stops."""
        yield
        worker.shutdown(wait=True, cancel_futures=True)

    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, redirect_slashes=False, lifespan=run_lifespan)

    def extract_upload(data: bytes, country: str | None) -> dict:
        """Run the Engine on a private temporary copy that is removed on every outcome."""
        with tempfile.TemporaryDirectory(prefix="warthoth-") as directory:
            path = Path(directory, "upload")
            path.write_bytes(data)
            return extract_invoice(path, reader, tolerance, limits, country)

    @app.exception_handler(HTTPException)
    async def format_http_error(_request: Request, error: HTTPException) -> JSONResponse:
        """Keep framework details out of the answer."""
        code = {400: "invalid_request", 404: "not_found", 405: "method_not_allowed"}
        return JSONResponse({"error": {"code": code.get(error.status_code, "request_refused")}}, error.status_code)

    @app.exception_handler(Exception)
    async def format_internal_error(_request: Request, _error: Exception) -> JSONResponse:
        """Say nothing about an internal fault; the guard logs its type."""
        return JSONResponse({"error": {"code": "internal_error"}}, 500)

    @app.get("/v1/health")
    async def read_health() -> dict:
        """Minimal health of the service."""
        return {"status": "ok", "engine_version": __version__, "has_reader": reader is not None}

    @app.post("/v1/extractions")
    async def create_extraction(request: Request) -> JSONResponse:
        """Extract the single uploaded file, with an optional country; its client name is ignored."""
        async with request.form(max_files=1, max_fields=1) as form:
            upload = form.get("file")
            if (not isinstance(upload, UploadFile) or len(form.getlist("file")) != 1
                    or set(form) - {"file", "country"}):
                return JSONResponse({"error": {"code": "one_file_required"}}, 400)
            try:
                country = parse_country_code(form["country"]) if form.get("country") else default_country
            except (ValueError, AttributeError):
                return JSONResponse({"error": {"code": "invalid_country"}}, 400)
            data = await upload.read()
        if len(data) > limits.max_bytes:
            return JSONResponse({"error": {"code": "file_too_large"}}, 413)
        result = await asyncio.get_running_loop().run_in_executor(worker, extract_upload, data, country)
        failure = result["failure"]
        _LOGGER.info("extraction decision=%s code=%s seconds=%s", result["decision"],
                     failure and failure["code"], result["metadata"]["seconds"])
        return _build_answer(result)

    return RequestGuard(app, token, {f"127.0.0.1:{port}", f"localhost:{port}"},
                        limits.max_bytes + _MULTIPART_OVERHEAD, 1 + _WAITING_REQUESTS)
