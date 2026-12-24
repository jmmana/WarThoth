"""The Engine operation: one invoice file in, one verified result out."""

import hashlib
import time
from decimal import Decimal
from pathlib import Path

from warthoth_lab.evaluation.build_case_result import build_case_result
from warthoth_lab.inference.build_contract_document import build_contract_document
from warthoth_lab.inference.rename_standard_answer import rename_standard_answer
from warthoth_lab.standard.detect_country import detect_country
from warthoth_lab.standard.parse_country_code import parse_country_code

from .build_reader_prompt import build_reader_prompt
from .build_review_reasons import build_review_reasons
from .build_run_identity import build_run_identity
from .engine_error import EngineError
from .input_limits import InputLimits
from .is_tax_authority import is_tax_authority
from .is_xml_content import is_xml_content
from .is_zip_content import is_zip_content
from .list_lost_values import list_lost_values
from .page_reader import PageReader
from .read_input_file import read_input_file
from .read_invoice_answer import read_invoice_answer
from .read_xml_document import read_xml_document
from .read_zip_package import read_zip_package
from .render_input_pages import render_input_pages


def _read_country(answer: dict) -> str | None:
    """Return the country code the model wrote, or None when it is not one."""
    try:
        return parse_country_code(answer.get("country") or "")
    except (ValueError, AttributeError, TypeError):
        return None


def extract_invoice(path: Path, reader: PageReader | None, tolerance: Decimal = Decimal(1),
                    limits: InputLimits = InputLimits(), country: str | None = None) -> dict:
    """Extract one invoice, optionally of a declared country, and accept it, ask for review or fail."""
    started = time.perf_counter()
    identity, fingerprint = build_run_identity(reader, tolerance, limits, False, country)
    result = {"decision": "failed", "reasons": [], "failure": None, "raw_output": None, "is_cut": None,
              "document": None, "checks": None,
              "metadata": {"input_sha256": None, "page_count": None, **identity, "is_model_used": False,
                           "reading_warnings": [], "country": country, "country_values": {},
                           "settings_fingerprint": fingerprint, "seconds": None}}
    stage = "input"
    try:
        data = read_input_file(path, limits.max_bytes)
        result["metadata"]["input_sha256"] = hashlib.sha256(data).hexdigest()
        lost_values, is_cut, package_reasons, model_reasons = [], False, [], []
        found_country = model_country = None
        is_zip = is_zip_content(data)
        if is_zip or is_xml_content(data):
            identity, fingerprint = build_run_identity(reader, tolerance, limits, True, country)
            result["metadata"] |= identity | {"settings_fingerprint": fingerprint}
            if is_zip:
                data, pdf_names = read_zip_package(data)
                result["metadata"] |= {"container": "zip", "pdf_name": pdf_names[0] if len(pdf_names) == 1 else None}
                # Several PDFs may mean several invoices, so a person decides.
                if len(pdf_names) > 1:
                    package_reasons = [{"code": "several_pdfs"}]
            stage = "parse"
            reading = read_xml_document(data, limits)
            result["metadata"]["cufe"] = reading.cufe
            result["metadata"]["country_values"] = reading.country_values
            document, found_country = reading.extraction, reading.country
            result["metadata"]["reading_warnings"] = reading.warnings
            lost_values = [warning.partition(":")[2] for warning in reading.warnings
                           if warning.startswith("invalid_value:")]
        else:
            images = render_input_pages(data, limits)
            result["metadata"]["page_count"] = len(images)
            if reader is None:
                raise EngineError("model", "no_reader", "No model is configured; only XML can be read.")

            stage = "read"
            prompt = build_reader_prompt(reader, country)
            answer, raw_text, is_cut = read_invoice_answer(reader, images, prompt)
            result["raw_output"], result["is_cut"] = raw_text, is_cut
            result["metadata"]["is_model_used"] = reader.model_id != "replay"

            stage = "parse"
            if answer is None:
                code = "answer_cut" if is_cut else "invalid_json"
                raise EngineError(stage, code, "The answer holds no complete JSON object.")

            stage = "normalize"
            if reader.is_standard:
                model_country = _read_country(answer)
                answer = rename_standard_answer(answer)
            document = build_contract_document(answer, has_contract_format=reader.adapter is not None)
            lost_values = list_lost_values(answer, document)
            # The page names the tax office, and the model may take it for the seller. An XML cannot be misread so.
            if is_tax_authority(document.get("issuer") or {}):
                model_reasons = [{"code": "issuer_is_tax_authority", "path": "/issuer/tax_id"}]

        stage = "verify"
        # The lab decides a case against a reference; an empty one leaves only the reference-free rules.
        case = build_case_result({"id": "input", "reference": {}, "prediction": {"output": document}}, tolerance)
        checks = {"contract_errors": case["contract_errors"], "missing_essentials": case["missing_essentials"],
                  "arithmetic": case["checks"]}
        reasons = build_review_reasons(checks, lost_values, is_cut, case["decision"] != "auto_accepted")
        reasons += package_reasons + model_reasons
        # A currency of a single country is printed evidence; the model sometimes guesses another one.
        found_country = found_country or detect_country(document) or model_country
        # The declared country is kept, but a person must look when the invoice says otherwise.
        if country and found_country and country != found_country:
            reasons.append({"code": "country_mismatch", "path": "/country",
                            "expected": country, "observed": found_country})
        result["metadata"]["country"] = country or found_country
        result |= {"document": document, "checks": checks, "reasons": reasons,
                   "decision": "needs_review" if reasons else "accepted"}
    except EngineError as error:
        result["failure"] = {"stage": error.stage, "code": error.code, "message": error.message}
    except Exception as error:  # Any other fault is reported as a failure, never as a partial success.
        result["failure"] = {"stage": stage, "code": "unexpected_error", "message": type(error).__name__}
    result["metadata"]["seconds"] = round(time.perf_counter() - started, 3)
    return result
