"""XML namespaces and document kinds of UBL 2.1."""

UBL_PREFIX = "urn:oasis:names:specification:ubl:schema:xsd:"

NAMESPACES = {"cac": f"{UBL_PREFIX}CommonAggregateComponents-2", "cbc": f"{UBL_PREFIX}CommonBasicComponents-2"}

READABLE_ROOTS = {
    f"{{{UBL_PREFIX}{kind}-2}}{kind}": kind for kind in ("Invoice", "CreditNote", "DebitNote", "AttachedDocument")
}

REJECTED_KINDS = ("ApplicationResponse", "NominaIndividual", "NominaIndividualDeAjuste")
