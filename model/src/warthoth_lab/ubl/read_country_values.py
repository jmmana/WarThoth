"""Country of an electronic document and the fields only that country uses."""

import re
from xml.etree.ElementTree import Element

from .read_element_text import read_element_text
from .ubl_namespaces import NAMESPACES

_UBL_EXTENSIONS = "{urn:oasis:names:specification:ubl:schema:xsd:CommonExtensionComponents-2}UBLExtensions"


def read_country_values(root: Element, document_kind: str) -> tuple[str | None, dict]:
    """Return the country the document itself states, if any, and its own field values."""
    if not (read_element_text(root, "cbc:ProfileID") or "").upper().startswith("DIAN"):
        code = root.find("cac:AccountingSupplierParty//cac:Country/cbc:IdentificationCode", NAMESPACES)
        text = "" if code is None or code.text is None else code.text.strip().upper()
        if not text and read_element_text(root, "cbc:DocumentCurrencyCode") == "COP":
            text = "CO"
        if text != "CO":
            return text if re.fullmatch("[A-Z]{2}", text) else None, {}
    unique_code = read_element_text(root, "cbc:UUID")
    if document_kind != "Invoice":
        return "CO", {"cude": unique_code}
    resolution = root.find(f"{_UBL_EXTENSIONS}//{{*}}InvoiceAuthorization")
    text = "" if resolution is None or resolution.text is None else resolution.text.strip()
    return "CO", {"cufe": unique_code, "dian_resolution": text or None}
