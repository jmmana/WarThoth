"""Withholdings each country prints on its invoices: code, rates, base and printed names."""


def list_withholding_rules() -> dict[str, tuple[tuple, ...]]:
    """List the withholdings of every country that uses them; Colombia takes its names from the wording."""
    income, vat, other = "RET_FUENTE", "RET_IVA", "OTHER"
    return {
        "CO": (("RET_FUENTE", ("2.5", "3.5", "4", "11"), "subtotal", ()),
               ("RET_ICA", ("4.14", "6.9", "9.66", "11.04", "13.8"), "subtotal", ()),
               ("RET_IVA", ("15",), "tax", ())),
        "MX": ((income, ("10", "1.25"), "subtotal", ("Retención ISR", "ISR Retenido", "Ret. ISR")),
               (vat, ("10.67", "4"), "subtotal", ("Retención IVA", "IVA Retenido", "Ret. IVA"))),
        "PE": ((vat, ("3", "6"), "subtotal", ("Retención IGV", "Ret. IGV")),
               (other, ("10", "12", "4"), "subtotal", ("Detracción", "Detracción SPOT"))),
        "CL": ((income, ("13.75", "14.5"), "subtotal", ("Retención honorarios", "Impuesto retenido", "Retención")),),
        "AR": ((income, ("2", "6"), "subtotal", ("Ret. Ganancias", "Retención Imp. a las Ganancias")),
               (other, ("1.5", "3"), "subtotal", ("Ret. IIBB", "Retención Ingresos Brutos")),
               (vat, ("50",), "tax", ("Ret. IVA", "Retención de IVA"))),
        "EC": ((income, ("1", "1.75", "2.75", "10"), "subtotal", ("Retención en la fuente", "Ret. Renta")),
               (vat, ("30", "70", "100"), "tax", ("Retención IVA", "Ret. IVA"))),
        "UY": ((vat, ("60", "90"), "tax", ("Retención IVA", "Resguardo IVA")),
               (income, ("7", "12"), "subtotal", ("Retención IRPF", "Retención IRAE"))),
        "CR": ((income, ("2", "15"), "subtotal", ("Retención renta", "Retención en la fuente")),),
        "DO": ((income, ("10", "2"), "subtotal", ("Retención ISR", "Ret. ISR")),
               (vat, ("30", "100"), "tax", ("Retención ITBIS", "ITBIS retenido"))),
        "PA": ((vat, ("50",), "tax", ("Retención ITBMS", "ITBMS retenido")),),
        "ES": ((income, ("15", "7", "19"), "subtotal", ("Retención IRPF", "IRPF", "Ret. IRPF")),),
        "IT": ((income, ("20", "23", "4"), "subtotal", ("Ritenuta d'acconto", "Ritenuta", "R.A.")),),
        "PT": ((income, ("25", "11.5", "23"), "subtotal", ("Retenção na fonte", "Retenção IRS", "Ret. IRS")),),
    }
