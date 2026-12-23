"""Writes cases.json, the shared test vectors. All data is invented."""

import json
from pathlib import Path

_INVOICE = {"schema_version": "1.0", "country": "CO", "number": "000017", "currency": "COP",
            "issue_date": "2026-01-15", "issuer": {"name": "Proveedor Inventado", "tax_id": "999999999"},
            "totals": {"subtotal": "150000.00", "tax": "21500.10", "total": "12345678901234567.89"},
            "country_fields": {"cufe": "0" * 96}}
_ACCEPTED = {"decision": "accepted", "reasons": [], "failure": None, "invoice": _INVOICE,
             "metadata": {"input_sha256": "0" * 64, "seconds": 0.5}}


def _engine_failure(stage: str, code: str) -> dict:
    """Shape of a failed extraction."""
    return {"decision": "failed", "error": {"stage": stage, "code": code, "message": "Invented message."}}


def _case(name, operation="extract", status=200, body=None, headers=None, delay=0, timeout=10,
          error=None, close=False, country=None):
    """One request, the fake answer and what the client must report."""
    return {"name": name, "operation": operation, "token": f"invented-token-{name}-" + "x" * 24,
            "timeout_seconds": timeout, "country": country,
            "response": {"status": status, "body": body, "headers": headers or {}, "delay_seconds": delay,
                         "close_without_answer": close},
            "expected_error": error, "expected_result": body if error is None else None}


def _error(type_name, code, status=None, stage=None, retry_after=None):
    """Error that every client must raise, in neutral names."""
    return {"type": type_name, "code": code, "status": status, "stage": stage, "retry_after": retry_after}


CASES = [
    _case("health_ok", "health", body={"status": "ok", "engine_version": "0.0.0", "has_reader": False}),
    _case("extract_accepted", body=_ACCEPTED),
    _case("extract_with_country", body=_ACCEPTED, country="CO"),
    _case("invalid_country", status=400, body={"error": {"code": "invalid_country"}}, country="Colombia",
          error=_error("request_refused", "invalid_country", 400)),
    _case("extract_needs_review", body=_ACCEPTED | {"decision": "needs_review", "reasons": [{"code": "invented_reason"}]}),
    _case("unauthorized", "health", 401, {"error": {"code": "unauthorized"}},
          error=_error("request_refused", "unauthorized", 401)),
    _case("file_too_large", status=413, body={"error": {"code": "file_too_large"}},
          error=_error("request_refused", "file_too_large", 413)),
    _case("unsupported_format", status=415, body=_engine_failure("input", "unsupported_format"),
          error=_error("request_refused", "unsupported_format", 415, "input")),
    _case("busy", status=503, body={"error": {"code": "busy"}}, headers={"retry-after": "5"},
          error=_error("service_unavailable", "busy", 503, retry_after=5)),
    _case("no_reader", status=503, body=_engine_failure("model", "no_reader"),
          error=_error("service_unavailable", "no_reader", 503, "model")),
    _case("internal_error", status=500, body={"error": {"code": "internal_error"}},
          error=_error("service", "internal_error", 500)),
    _case("not_json", body="not json", error=_error("service", "invalid_response", 200)),
    _case("redirect_not_followed", status=302, headers={"location": "/v1/health"},
          error=_error("service", "unexpected_status", 302)),
    _case("timeout", delay=2, timeout=0.3, body=_ACCEPTED, error=_error("timeout", "timeout")),
    _case("connection_closed", close=True, error=_error("service", "connection_failed")),
]

if __name__ == "__main__":
    Path(__file__).with_name("cases.json").write_text(json.dumps(CASES, indent=1) + "\n", encoding="utf-8")
