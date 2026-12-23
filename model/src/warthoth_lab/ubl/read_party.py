"""Issuer and receiver of a document."""

from xml.etree.ElementTree import Element

from .read_element_text import read_element_text
from .ubl_namespaces import NAMESPACES

NIT_SCHEME = "31"


def read_party(root: Element, role_path: str) -> dict:
    """Return name and tax id of the party under an exact path from the root."""
    party = root.find(f"{role_path}/cac:Party", NAMESPACES)
    name = (
        read_element_text(party, "cac:PartyTaxScheme/cbc:RegistrationName")
        or read_element_text(party, "cac:PartyLegalEntity/cbc:RegistrationName")
        or read_element_text(party, "cac:PartyName/cbc:Name")
    )
    for path in ("cac:PartyTaxScheme/cbc:CompanyID", "cac:PartyLegalEntity/cbc:CompanyID"):
        tax_id = read_element_text(party, path)
        if tax_id:
            element = party.find(path, NAMESPACES)
            check_digit = element.get("schemeID", "").strip()
            is_nit = element.get("schemeName", NIT_SCHEME) == NIT_SCHEME
            if is_nit and len(check_digit) == 1 and check_digit.isdigit() and "-" not in tax_id:
                tax_id = f"{tax_id}-{check_digit}"
            return {"name": name, "tax_id": tax_id}
    return {"name": name, "tax_id": None}
