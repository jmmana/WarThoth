"""Routes that correct, decide and export."""

import json
from decimal import Decimal

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from warthoth_engine.input_limits import InputLimits
from warthoth_lab.standard.build_standard_invoice import build_standard_invoice
from warthoth_lab.standard.detect_country import detect_country

from .api_error import ApiError
from .build_csv_export import build_csv_export
from .check_revision_document import check_revision_document
from .document_store import DocumentStore
from .parse_json_body import parse_json_body

_MAX_REASON = 500
# Facts about the file itself, which no correction of the data can solve.
_FILE_REASONS = ("several_pdfs",)


def _read_expected(body: dict) -> int:
    """Return the revision the client says it saw."""
    expected = body.get("expected_revision")
    if type(expected) is not int or not 0 < expected < 2**31:
        raise ApiError(400, "invalid_request", "Falta expected_revision.")
    return expected


def _read_reason(body: dict) -> str | None:
    """Return the trimmed reason, or None when empty."""
    reason = body.get("reason")
    if reason is not None and (not isinstance(reason, str) or len(reason) > _MAX_REASON):
        raise ApiError(400, "invalid_request", "El motivo no es válido.")
    return (reason or "").strip() or None


def add_review_routes(app: FastAPI, store: DocumentStore, tolerance: Decimal, limits: InputLimits) -> None:
    """Add revisions, decisions and exports."""

    def save_revision(document_id: str, body: dict) -> dict:
        """Validate a correction with the Engine rules and keep it."""
        expected, reason, document = _read_expected(body), _read_reason(body), body.get("document")
        if reason is None:
            raise ApiError(400, "reason_required", "Una corrección exige un motivo.")
        if not isinstance(document, dict):
            raise ApiError(400, "invalid_request", "Falta document.")
        for name in ("lines", "header_taxes"):
            if isinstance(document.get(name), list) and len(document[name]) > limits.max_lines:
                raise ApiError(413, "too_many_lines", "El documento tiene demasiadas filas.")
        try:
            checks, reasons = check_revision_document(document, tolerance)
        except Exception as error:  # Unusual values can break the arithmetic; nothing is kept.
            raise ApiError(400, "invalid_document", "El documento no se puede validar.") from error
        revisions = store.get_detail(document_id)["revisions"]
        file_reasons = [item for item in revisions[-1]["reasons"] if item["code"] in _FILE_REASONS] if revisions else []
        store.add_revision(document_id, expected, document, reason, checks, file_reasons + reasons)
        return store.get_detail(document_id)

    @app.post("/v1/documents/{document_id}/revisions")
    async def create_revision(document_id: str, request: Request) -> JSONResponse:
        """Keep a correction as a new revision."""
        return JSONResponse(save_revision(document_id, parse_json_body(await request.body())), 201)

    @app.post("/v1/documents/{document_id}/decisions")
    async def create_decision(document_id: str, request: Request) -> JSONResponse:
        """Approve or return the named revision."""
        body = parse_json_body(await request.body())
        decision = body.get("decision")
        if decision not in ("approved", "returned"):
            raise ApiError(400, "invalid_request", "La decisión no es válida.")
        store.add_decision(document_id, _read_expected(body), decision, _read_reason(body))
        return JSONResponse(store.get_detail(document_id), 201)

    @app.get("/v1/documents/{document_id}/export")
    def export_document(document_id: str) -> Response:
        """Return the approved invoice in the standard format."""
        store.get_summary(document_id)
        approved = store.list_approved(document_id)
        if not approved:
            raise ApiError(409, "not_approved", "El documento no está aprobado.")
        document, metadata = approved[0]["document"], approved[0]["metadata"]
        # A correction may change the currency, so an undeclared country is looked up again when unknown.
        country = metadata.get("country") or detect_country(document)
        invoice = build_standard_invoice(document, country, metadata.get("country_values"))
        content = json.dumps(invoice, ensure_ascii=False, indent=1)
        return Response(content, media_type="application/json",
                        headers={"content-disposition": f'attachment; filename="{approved[0]["id"]}.json"'})

    @app.get("/v1/export")
    def export_approved(format: str = "csv") -> Response:
        """Return one CSV row per approved document."""
        if format != "csv":
            raise ApiError(400, "invalid_request", "Solo se admite format=csv.")
        return Response(build_csv_export(store.list_approved()), media_type="text/csv; charset=utf-8",
                        headers={"content-disposition": 'attachment; filename="warthoth-aprobados.csv"'})
