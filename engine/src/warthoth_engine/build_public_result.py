"""The result as every client receives it."""

from warthoth_lab.standard.build_standard_invoice import build_standard_invoice
from warthoth_lab.standard.map_standard_path import map_standard_path

# The country values already travel inside the invoice.
_INTERNAL_METADATA = ("cufe", "country", "country_values")


def _name_reason(reason: dict) -> dict:
    """Point a reason to the field names of the standard invoice."""
    named = dict(reason)
    if "path" in named:
        named["path"] = map_standard_path(named["path"])
    if "detail" in named:
        path, separator, message = named["detail"].partition(": ")
        named["detail"] = map_standard_path(path) + separator + message
    return named


def build_public_result(result: dict) -> dict:
    """Build the public result: the decision and the standard invoice, without the internal document."""
    document, metadata = result["document"], result["metadata"]
    invoice = document and build_standard_invoice(document, metadata["country"], metadata["country_values"])
    return {"decision": result["decision"], "reasons": [_name_reason(reason) for reason in result["reasons"]],
            "failure": result["failure"], "invoice": invoice,
            "metadata": {name: value for name, value in metadata.items() if name not in _INTERNAL_METADATA}}
