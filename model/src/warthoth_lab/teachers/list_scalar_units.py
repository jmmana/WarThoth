"""Single value fields a teacher can propose."""

from ..standard.field_names import HEADER, PARTY, TOTALS


def list_scalar_units() -> list[str]:
    """List the dotted names of the fields that appear once per document, taxes included as one unit."""
    return ["family", *(f"header.{name}" for name in HEADER),
            *(f"{party}.{name}" for party in ("issuer", "receiver") for name in PARTY),
            "header_taxes", *(f"totals.{name}" for name in TOTALS)]
