"""Processing of one file of the input folder."""

import hashlib
import json
from decimal import Decimal
from pathlib import Path

from .build_run_identity import build_run_identity
from .extract_invoice import extract_invoice
from .input_limits import InputLimits
from .is_xml_content import is_xml_content
from .page_reader import PageReader
from .write_result_file import write_result_file


def _is_already_processed(output: Path, digest: str, fingerprint: str) -> bool:
    """Tell whether a final result exists for this content and these settings."""
    try:
        previous = json.loads(output.read_bytes())
        failure = previous["failure"]
        # Faults of the model or the machine are retried; faults of the file are final.
        return (previous["metadata"]["input_sha256"] == digest
                and previous["metadata"]["settings_fingerprint"] == fingerprint
                and (failure is None or failure["stage"] in ("input", "parse")))
    except (OSError, ValueError, KeyError, TypeError):
        return False


def extract_folder_file(path: Path, output: Path, reader: PageReader | None, tolerance: Decimal,
                        limits: InputLimits) -> str:
    """Write the result of one file and return its decision, or 'skipped'."""
    with path.open("rb") as source:
        head = source.read(4096)
        source.seek(0)
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    _, fingerprint = build_run_identity(reader, tolerance, limits, is_xml_content(head))
    if _is_already_processed(output, digest, fingerprint):
        return "skipped"
    result = extract_invoice(path, reader, tolerance, limits)
    # A file refused before being read still needs its identity, or it would be processed every time.
    if result["metadata"]["input_sha256"] is None:
        result["metadata"] |= {"input_sha256": digest, "settings_fingerprint": fingerprint}
    output.parent.mkdir(parents=True, exist_ok=True)
    write_result_file(output, result)
    return result["decision"]
