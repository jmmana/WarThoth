"""Currency, tax, number and address habits of every country the generator can imitate."""

# In a tax id pattern # is a digit and @ a letter; every pattern holds a part no real id can have.
_EURO = {"currency": "EUR", "symbols": ("€", ""), "places": 2, "scale": 1}


def _build_style(language: str, tax_name: str, rates: tuple[str, ...], tax_label: tuple[str, ...], tax_id: str,
                 suffixes: tuple[str, ...], **options) -> dict:
    """Complete a country style with the default options."""
    style = {"language": language, "tax_name": tax_name, "rates": rates, "tax_label": tax_label, "tax_id": tax_id,
             "suffixes": suffixes, "currency": "USD", "symbols": ("$", "$ ", ""), "places": 2, "scale": 1,
             "number_styles": ("us",), "date_styles": ("slash", "dash", "iso", "long", "month"),
             "is_symbol_last": False}
    style.update(options)
    return style


def list_country_styles() -> dict[str, dict]:
    """List the style of each country by its two letter code; Colombia has its own richer generator."""
    dotted = {"number_styles": ("latin",)}
    european = {**_EURO, **dotted, "is_symbol_last": True}
    return {
        "MX": _build_style("es", "IVA", ("16", "8", "0"), ("RFC", "R.F.C."), "@@@990231@@#",
                           ("S.A. de C.V.", "S. de R.L. de C.V."), currency="MXN", scale=15),
        "PE": _build_style("es", "IGV", ("18",), ("RUC", "R.U.C."), "00#########", ("S.A.C.", "E.I.R.L.", "S.A."),
                           currency="PEN", symbols=("S/ ", "S/", ""), scale=4),
        "CL": _build_style("es", "IVA", ("19",), ("RUT", "R.U.T."), "00.###.###-#", ("SpA", "Ltda."),
                           currency="CLP", places=0, scale=900, **dotted),
        "AR": _build_style("es", "IVA", ("21", "10.5", "27"), ("CUIT", "C.U.I.T."), "00-########-#",
                           ("S.R.L.", "S.A."), currency="ARS", scale=900, **dotted),
        "EC": _build_style("es", "IVA", ("15", "0"), ("RUC", "R.U.C."), "00########001", ("Cía. Ltda.", "S.A.S.")),
        "UY": _build_style("es", "IVA", ("22", "10"), ("RUT",), "00##########", ("S.R.L.", "S.A."),
                           currency="UYU", symbols=("$", "$U ", ""), scale=40, **dotted),
        "CR": _build_style("es", "IVA", ("13", "4"), ("Cédula jurídica", "Céd. Jur."), "0-000-######",
                           ("S.R.L.", "S.A."), currency="CRC", symbols=("₡", "CRC ", ""), scale=500),
        "DO": _build_style("es", "ITBIS", ("18", "16"), ("RNC",), "0-00-#####-#", ("S.R.L.", "E.I.R.L."),
                           currency="DOP", symbols=("RD$", "RD$ ", ""), scale=60),
        "PA": _build_style("es", "ITBMS", ("7", "0"), ("RUC",), "000####-1-###### DV ##", ("S.A.", "Corp."),
                           symbols=("B/. ", "$", "")),
        "ES": _build_style("es", "IVA", ("21", "10", "4"), ("NIF", "CIF", "N.I.F."), "B00######",
                           ("S.L.", "S.A.", "S.L.U."), **european),
        "US": _build_style("en", "Sales Tax", ("8.25", "6.25", "7", "0"), ("EIN", "Tax ID"), "00-#######",
                           ("LLC", "Inc.", "Corp."), date_styles=("us_slash", "us_long", "iso"), has_single_rate=True),
        "GB": _build_style("en", "VAT", ("20", "5", "0"), ("VAT No.", "VAT Reg No"), "GB 000 #### ##",
                           ("Ltd", "PLC", "Limited"), currency="GBP", symbols=("£", "")),
        "IE": _build_style("en", "VAT", ("23", "13.5"), ("VAT No.", "VAT Number"), "IE0000###@", ("Ltd", "DAC"),
                           **_EURO),
        "CA": _build_style("en", "GST", ("5",), ("GST No.", "Business No."), "00000####RT0001", ("Inc.", "Ltd."),
                           currency="CAD", symbols=("$", "CA$", ""), date_styles=("iso", "us_long", "month")),
        "AU": _build_style("en", "GST", ("10",), ("ABN", "A.B.N."), "00 ### ### ###", ("Pty Ltd",), currency="AUD"),
        "FR": _build_style("fr", "TVA", ("20", "10", "5.5"), ("N° TVA", "TVA intracom."), "FR00 000 ### ###",
                           ("SARL", "SAS", "SA"), **{**european, "number_styles": ("space",)},
                           date_styles=("slash", "dash", "long")),
        "DE": _build_style("de", "MwSt.", ("19", "7"), ("USt-IdNr.", "USt-ID"), "DE000######", ("GmbH", "AG", "KG"),
                           **european, date_styles=("dot", "long", "iso")),
        "IT": _build_style("it", "IVA", ("22", "10", "4"), ("P. IVA", "Partita IVA"), "0000#######",
                           ("S.r.l.", "S.p.A."), **european, ),
        "PT": _build_style("pt", "IVA", ("23", "13", "6"), ("NIF", "Contribuinte"), "000######",
                           ("Lda.", "S.A.", "Unipessoal Lda."), **european),
    }
