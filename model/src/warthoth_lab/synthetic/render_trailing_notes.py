"""HTML of notes and tables that follow an invoice and hold no product line."""

import random

_NOTES = {
    "es": ("Esta factura se asimila en sus efectos a una letra de cambio de fantasía.", "Numeración autorizada {code} desde 1 hasta {high}, vigencia {months} meses.",
           "Pague en la cuenta ficticia No. {account} del Banco Imaginario.", "No se aceptan devoluciones después de {days} días.",
           "Actividad económica {activity}. Régimen de ensueño, no responsable."),
    "en": ("Payment to fictional account {account}, Storybook Bank.", "Goods cannot be returned after {days} days.",
           "Late payments bear {rate}% interest per month.", "Series authorised {code}, numbers 1 to {high}."),
    "fr": ("Règlement sur le compte fictif {account}, Banque Imaginaire.", "Aucun retour après {days} jours.", "Pénalités de retard : {rate} % par mois."),
    "de": ("Zahlung auf das fiktive Konto {account}, Märchenbank.", "Keine Rückgabe nach {days} Tagen.", "Verzugszinsen: {rate} % pro Monat."),
    "it": ("Pagamento sul conto fittizio {account}, Banca Immaginaria.", "Nessun reso dopo {days} giorni.", "Interessi di mora: {rate}% al mese."),
    "pt": ("Pagamento na conta fictícia {account}, Banco Imaginário.", "Sem devoluções após {days} dias.", "Juros de mora: {rate}% ao mês."),
}
_TABLES = {
    "es": (("Descuentos y recargos globales", ("Nro.", "Tipo", "Código", "Descripción", "%", "Valor")),
           ("Documentos de referencia", ("Tipo", "Número", "Fecha")), ("Anticipos", ("Nro.", "Descripción", "Valor"))),
    "en": (("Document discounts and charges", ("No.", "Type", "Description", "%", "Amount")), ("Advances", ("No.", "Description", "Amount"))),
    "fr": (("Remises et frais", ("N°", "Description", "%", "Montant")),), "de": (("Rabatte und Zuschläge", ("Nr.", "Beschreibung", "%", "Betrag")),),
    "it": (("Sconti e maggiorazioni", ("N.", "Descrizione", "%", "Importo")),), "pt": (("Descontos e encargos", ("N.º", "Descrição", "%", "Valor")),),
}


def render_trailing_notes(count: int, language: str, seed: str) -> str:
    """Render the notes, some of them as empty tables; no label ever holds what they print."""
    generator = random.Random(f"{seed}:notes")
    blocks = []
    for _ in range(count):
        if generator.random() < 0.3:
            title, columns = generator.choice(_TABLES[language])
            cells = "".join(f'<th style="border:1px solid #999;padding:3px 8px">{column}</th>' for column in columns)
            blocks.append(f'<b>{title}</b><table style="border-collapse:collapse;width:100%"><tr>{cells}</tr></table>')
        else:
            text = " ".join(generator.sample(_NOTES[language], min(len(_NOTES[language]), generator.randint(1, 4))))
            blocks.append(text.format(
                account=f"000-{generator.randrange(10 ** 5):05d}-00", activity=generator.randint(1000, 9999),
                code=f"000{generator.randrange(10 ** 5):05d}", days=generator.choice((5, 8, 15, 30)),
                high=generator.randint(1, 90) * 1000, months=generator.choice((6, 12, 24)),
                rate=generator.choice(("1.5", "2", "2.1"))))
    return "".join(f'<div class="keep" style="margin:14px 0">{block}</div>' for block in blocks)
