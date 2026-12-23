"""Processing of one file of the input folder."""

import hashlib
import json
import time
from decimal import Decimal
from itertools import count
from pathlib import Path

from .build_public_result import build_public_result
from .build_run_identity import build_run_identity
from .extract_invoice import extract_invoice
from .input_limits import InputLimits
from .is_xml_content import is_xml_content
from .is_zip_content import is_zip_content
from .page_reader import PageReader
from .read_stored_result import read_stored_result
from .write_result_file import write_result_file

_RETRY_SECONDS = 1.0


def _choose_output(target: Path, name: str, digest: str) -> Path:
    """Return a result path that does not hold the result of other content."""
    for number in count(1):
        output = target / (f"{name}.json" if number == 1 else f"{name}-{number}.json")
        if not output.exists():
            return output
        try:
            if json.loads(output.read_bytes())["metadata"]["input_sha256"] == digest:
                return output
        except (OSError, ValueError, KeyError, TypeError):
            pass


def extract_folder_file(path: Path, target: Path, name: str, reader: PageReader | None, tolerance: Decimal,
                        limits: InputLimits, index: dict, maximum_attempts: int = 1,
                        must_keep_results: bool = False, country: str | None = None) -> dict:
    """Write the result of one file and describe what happened; the index gains every final result."""
    with path.open("rb") as source:
        head = source.read(4096)
        source.seek(0)
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    _, fingerprint = build_run_identity(reader, tolerance, limits, is_xml_content(head) or is_zip_content(head),
                                        country)
    # Originals that leave the input free their names, so an older result must not be replaced.
    output = _choose_output(target, name, digest) if must_keep_results else target / f"{name}.json"
    result_name = output.relative_to(target).as_posix()
    key = digest, fingerprint
    entry = {"file": name, "decision": "skipped", "result_decision": None, "result": result_name,
             "duplicate_of": None, "failure_code": None, "attempts": 0, "moved_to": None}
    stored = read_stored_result(output)
    if stored is not None and stored[0] == key:
        return entry | {"result_decision": stored[1]}
    if key in index and index[key][0] != result_name:
        original, decision = index[key]
        return entry | {"decision": "duplicate", "result_decision": decision, "result": None,
                        "duplicate_of": original}
    for attempt in range(1, maximum_attempts + 1):
        result = extract_invoice(path, reader, tolerance, limits, country)
        failure = result["failure"]
        # A missing model is a setting, so trying again cannot help.
        is_retryable = (failure is not None and failure["stage"] not in ("input", "parse")
                        and failure["code"] != "no_reader")
        if not is_retryable or attempt == maximum_attempts:
            break
        time.sleep(_RETRY_SECONDS)
    # A file refused before being read still needs its identity, or it would be processed every time.
    if result["metadata"]["input_sha256"] is None:
        result["metadata"] |= {"input_sha256": digest, "settings_fingerprint": fingerprint}
    output.parent.mkdir(parents=True, exist_ok=True)
    write_result_file(output, build_public_result(result))
    for old_key in [old for old, value in index.items() if value[0] == result_name]:
        del index[old_key]
    if failure is None or failure["stage"] in ("input", "parse"):
        index[key] = result_name, result["decision"]
    return entry | {"decision": result["decision"], "result_decision": result["decision"],
                    "failure_code": failure and failure["code"], "attempts": attempt}
