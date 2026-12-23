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
    invoice = build_standard_invoice(row["reference"], country, values)
    if is_hidden and values is not None:
        # Without a country the prompt cannot name its own fields, so the answer has none either.
        invoice["country_fields"] = {}
    # Only the generator knows the printed name of a foreign tax; Colombian names come from the tax code.
    if row.get("tax_name"):
        for tax in [*invoice["taxes"], *(tax for line in invoice["lines"] for tax in line["taxes"])]:
            tax["name"] = row["tax_name"]
    del invoice["schema_version"]
    answer = json.dumps(remove_omitted_fields(invoice, omitted), ensure_ascii=False, separators=(",", ":"))
    return build_standard_prompt(lead, None if is_hidden else country, omitted), answer
