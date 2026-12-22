"""The Engine operation: one invoice file in, one verified result out."""

import hashlib
import time
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path

from warthoth_lab.contract.list_contract_errors import SCHEMA_PATH
from warthoth_lab.evaluation.build_case_result import build_case_result
from warthoth_lab.inference.build_contract_document import build_contract_document
from warthoth_lab.inference.build_extraction_prompt import build_extraction_prompt
from warthoth_lab.inference.parse_model_json import parse_model_json

from . import __version__
from .build_review_reasons import build_review_reasons
from .build_settings_fingerprint import build_settings_fingerprint
from .engine_error import EngineError
from .input_limits import InputLimits
from .list_lost_values import list_lost_values
from .page_reader import PageReader
from .read_input_file import read_input_file
from .render_input_pages import render_input_pages

SCHEMA_VERSION = "0.1"


def extract_invoice(path: Path, reader: PageReader, tolerance: Decimal = Decimal(1),
                    limits: InputLimits = InputLimits()) -> dict:
    """Extract one invoice and decide whether it is accepted, needs review or failed."""
    started = time.perf_counter()
    prompt = build_extraction_prompt(reader.extract_lead)
    identity = {"model_id": reader.model_id, "model_revision": reader.revision, "adapter": reader.adapter,
                "schema_version": SCHEMA_VERSION, "engine_version": __version__}
    fingerprint = build_settings_fingerprint({
        **identity, "tolerance": tolerance, "limits": asdict(limits), "prompt": prompt, "reader": reader.settings,
        "schema_sha256": hashlib.sha256(SCHEMA_PATH.read_bytes()).hexdigest()})
    result = {"decision": "failed", "reasons": [], "failure": None, "raw_output": None, "is_cut": None,
              "document": None, "checks": None,
              "metadata": {"input_sha256": None, "page_count": None, **identity,
                           "settings_fingerprint": fingerprint, "seconds": None}}
    stage = "input"
    try:
        data = read_input_file(path, limits.max_bytes)
        result["metadata"]["input_sha256"] = hashlib.sha256(data).hexdigest()
        images = render_input_pages(data, limits)
        result["metadata"]["page_count"] = len(images)

        stage = "read"
        raw_text, is_cut = reader.read_pages(images, prompt)
        result["raw_output"], result["is_cut"] = raw_text, is_cut

        stage = "parse"
        answer = parse_model_json(raw_text)
        if answer is None:
            code = "answer_cut" if is_cut else "invalid_json"
            raise EngineError(stage, code, "The answer holds no complete JSON object.")

        stage = "normalize"
        document = build_contract_document(answer, has_contract_format=reader.adapter is not None)
        lost_values = list_lost_values(answer, document)

        stage = "verify"
        # The lab decides a case against a reference; an empty one leaves only the reference-free rules.
        case = build_case_result({"id": "input", "reference": {}, "prediction": {"output": document}}, tolerance)
        checks = {"contract_errors": case["contract_errors"], "missing_essentials": case["missing_essentials"],
                  "arithmetic": case["checks"]}
        reasons = build_review_reasons(checks, lost_values, is_cut, case["decision"] != "auto_accepted")
        result |= {"document": document, "checks": checks, "reasons": reasons,
                   "decision": "needs_review" if reasons else "accepted"}
    except EngineError as error:
        result["failure"] = {"stage": error.stage, "code": error.code, "message": error.message}
    except Exception as error:  # Any other fault is reported as a failure, never as a partial success.
        result["failure"] = {"stage": stage, "code": "unexpected_error", "message": type(error).__name__}
    result["metadata"]["seconds"] = round(time.perf_counter() - started, 3)
    return result
