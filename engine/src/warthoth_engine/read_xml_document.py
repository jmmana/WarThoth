"""Direct reading of a DIAN UBL XML, without any model."""

from warthoth_lab.ubl.invoice_reading import InvoiceReading
from warthoth_lab.ubl.read_invoice_xml import read_invoice_xml
from warthoth_lab.ubl.ubl_errors import UblReadError, UnsupportedDocumentError

from .engine_error import EngineError
from .input_limits import InputLimits


def read_xml_document(data: bytes, limits: InputLimits) -> InvoiceReading:
    """Read an invoice or note XML; the lab parser refuses any DOCTYPE, so no entity is ever expanded."""
    try:
        reading = read_invoice_xml(data)
    except UnsupportedDocumentError as error:
        raise EngineError("input", "unsupported_document",
                          f"This XML is not an invoice or note: {error.document_kind}.") from error
    except UblReadError as error:  # The lab message is a fixed code without document content.
        raise EngineError("input", str(error), "The XML was refused.") from error
    # The contract checks grow with the number of rows, so rows are bounded as pages are.
    if max(len(reading.extraction["lines"]), len(reading.extraction["header_taxes"])) > limits.max_lines:
        raise EngineError("input", "too_many_lines", f"The XML exceeds {limits.max_lines} rows.")
    return reading
