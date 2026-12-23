"""Identity and settings fingerprint of one kind of run."""

import hashlib
from dataclasses import asdict
from decimal import Decimal

from warthoth_lab.contract.list_contract_errors import SCHEMA_PATH
from warthoth_lab.inference.build_extraction_prompt import build_extraction_prompt

from . import __version__
from .build_settings_fingerprint import build_settings_fingerprint
from .input_limits import InputLimits
from .page_reader import PageReader

SCHEMA_VERSION = "0.1"


def build_run_identity(reader: PageReader | None, tolerance: Decimal, limits: InputLimits,
                       is_xml: bool, country: str | None = None) -> tuple[dict, str]:
    """Build what a result says about its producer; an XML run never depends on the model."""
    model = None if is_xml else reader
    identity = {"source": "xml" if is_xml else "pages",
                "model_id": model and model.model_id, "model_revision": model and model.revision,
                "adapter": model and model.adapter,
                "schema_version": SCHEMA_VERSION, "engine_version": __version__}
    fingerprint = build_settings_fingerprint({
        **identity, "tolerance": tolerance, "limits": asdict(limits), "country": country,
        "prompt": build_extraction_prompt(model.extract_lead) if model else None,
        "reader": model and model.settings,
        "schema_sha256": hashlib.sha256(SCHEMA_PATH.read_bytes()).hexdigest()})
    return identity, fingerprint
