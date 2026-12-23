"""Country suggested by the content of an invoice."""

# Only currencies used by a single country; USD or EUR say nothing.
_COUNTRY_BY_CURRENCY = {"COP": "CO", "MXN": "MX", "VES": "VE", "PEN": "PE", "CLP": "CL", "ARS": "AR", "BRL": "BR"}


def detect_country(document: dict) -> str | None:
    """Return the country its currency points to, or None when it cannot be known."""
    return _COUNTRY_BY_CURRENCY.get(document["header"]["currency"])
