"""Reading of the raw answers of one teacher."""

import json
from pathlib import Path

from ..inference.build_contract_document import build_contract_document
from ..inference.parse_model_json import parse_model_json
from ..inference.rename_standard_answer import rename_standard_answer
from .repair_json_brackets import repair_json_brackets
from .unify_answer_keys import unify_answer_keys


def load_teacher_answers(folder: Path, name: str) -> dict[str, dict]:
    """Return the contract documents of every readable answer in the shards of an extraction."""
    documents = {}
    for path in sorted(folder.glob(f"{name}-extract-*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            text = "" if row.get("is_cut") else row["output"] or ""
            answer = parse_model_json(text) or parse_model_json(repair_json_brackets(text))
            if answer is not None:
                # Teachers copy amounts as printed, so separators are interpreted here.
                documents[row["id"]] = build_contract_document(rename_standard_answer(unify_answer_keys(answer)))
    return documents
