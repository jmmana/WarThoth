"""Prompt and answer of one training document in the standard invoice format."""

import hashlib
import json

from ..contract.remove_omitted_fields import remove_omitted_fields
from ..inference.build_standard_prompt import build_standard_prompt
from ..standard.build_standard_invoice import build_standard_invoice
from ..standard.map_standard_field import map_standard_field

# Some prompts leave the country out, so the model also learns to work without it.
_SHARE_WITHOUT_COUNTRY = 30


def build_standard_example(row: dict, lead: str) -> tuple[str, str]:
    """Return the prompt and the compact JSON answer of one manifest row, asking only for annotated fields."""
    country, values = row.get("country"), row.get("country_values")
    omitted = [name for field in row.get("omitted_fields", ()) for name in map_standard_field(field)]
    if country is None:
        omitted.append("country")
    if values is None:
        omitted.append("country_fields")
    is_hidden = int(hashlib.sha256(row["id"].encode()).hexdigest(), 16) % 100 < _SHARE_WITHOUT_COUNTRY
    declared = None if is_hidden and not values else country
    document_type = row["reference"]["family"]
    invoice = build_standard_invoice(row["reference"], country, values)
    del invoice["schema_version"]
    answer = json.dumps(remove_omitted_fields(invoice, omitted), ensure_ascii=False, separators=(",", ":"))
    return build_standard_prompt(lead, declared, omitted, document_type), answer
