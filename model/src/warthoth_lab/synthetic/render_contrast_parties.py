"""HTML of the authority and the software maker, never marked as labelled values."""

import random
from html import escape

from .format_tax_id import format_tax_id

_TITLES = {
    "es": ("Documento validado por", "Validación previa", "Autorizado por", "Representación gráfica · Entidad de control",
           "Factura electrónica validada ante", "Numeración autorizada por", "Recibido y aceptado por"),
    "en": ("Validated by", "Cleared by", "Authorised by", "Electronic invoice registered with", "Approved by"),
    "fr": ("Validé par", "Autorisé par", "Facture enregistrée auprès de"),
    "de": ("Geprüft durch", "Freigegeben von", "Elektronisch registriert bei"),
    "it": ("Validato da", "Autorizzato da", "Documento trasmesso a"),
    "pt": ("Validado por", "Autorizado por", "Documento comunicado a"),
}
_MAKERS = {
    "es": ("Proveedor tecnológico", "Software fabricado por", "Impreso por", "Fabricante del software",
           "Elaborado con el software de", "Solución de facturación"),
    "en": ("Software provider", "Printed by", "Generated with software by"),
    "fr": ("Logiciel édité par", "Imprimé par"), "de": ("Software von", "Gedruckt von"),
    "it": ("Software di", "Stampato da"), "pt": ("Processado por programa de", "Impresso por"),
}


_VALIDATIONS = {
    "es": ("Documento validado", "Validado electrónicamente", "Firma y validación electrónica",
           "Representación gráfica de la factura electrónica", "Consulte este documento con su código único"),
    "en": ("Electronically validated", "Validated document", "Graphic representation of the electronic invoice"),
    "fr": ("Document validé électroniquement", "Représentation de la facture électronique"),
    "de": ("Elektronisch geprüftes Dokument", "Darstellung der elektronischen Rechnung"),
    "it": ("Documento validato elettronicamente", "Copia analogica della fattura elettronica"),
    "pt": ("Documento validado eletronicamente", "Representação da fatura eletrónica"),
}
_SQUARE = '<div style="width:72px;height:72px;flex:none;border:6px double #000"></div>'


def _write_short_identity(generator: random.Random, party: dict, label: str) -> str:
    """Write a tax id without its name, in one of the shapes a validation stamp prints."""
    if "tax_id" in party:
        return f"{label}{generator.choice((':', ': ', ' '))}{escape(party['tax_id'])}"
    number = generator.choice((party["number"], format_tax_id(party, False), format_tax_id(party, True)))
    return f"{generator.choice(('Nit:', 'NIT:', 'Nit: ', 'NIT ', 'Nit. '))}{number}"


def _render_short_mention(generator: random.Random, contrast: dict, language: str, label: str, place: str) -> str:
    """Render the authority as a bare or acronym tax id next to a validation text."""
    identity = _write_short_identity(generator, contrast["authority"], label)
    if contrast["form"] == "acronym":
        joint = generator.choice((" · ", " - ", " ", "<br>"))
        identity = f"<b>{contrast['acronym']}</b>{joint}{identity}"
    validation = generator.choice(_VALIDATIONS[language])
    text = generator.choice((f"{validation}<br>{identity}", f"{identity}<br>{validation}",
                             f"{validation} · {identity}", identity))
    size = generator.choice(("font-size:.8em", "font-size:1em", "font-size:1.2em"))
    if place == "last_page" and generator.random() < 0.5:
        return (f'<div class="keep outside" style="display:flex;gap:14px;align-items:center;margin-bottom:14px;'
                f'{size}">{_SQUARE}<div>{text}</div></div>')
    align = generator.choice(("left", "right", "center"))
    return f'<div class="keep outside" style="margin-bottom:12px;text-align:{align};{size}">{text}</div>'


def render_contrast_parties(contrast: dict, wording: dict, language: str, is_dotted: bool) -> dict[str, str]:
    """Render one block for each place that names the authority or the software maker."""
    generator = random.Random(f"{contrast['seed']}:contrast-style")
    authority, maker = contrast["authority"], contrast["maker"]
    label = wording["tax_id"]

    def describe(party: dict, separator: str) -> str:
        """Write a name and its tax id with one of several joints."""
        identity = f"{label} {escape(format_tax_id(party, is_dotted))}"
        return f"<b>{escape(party['name'])}</b>{separator}{identity}"

    blocks = {}
    is_maker_placed = False
    maker_line = f"{generator.choice(_MAKERS[language])}: {describe(maker, ' · ')}" if maker else ""
    for place in contrast["places"]:
        if place == "logo":
            style = generator.choice((
                "font-size:2.6em;font-weight:bold;letter-spacing:4px;margin-bottom:10px",
                "font-size:2em;font-weight:bold;text-align:right;margin-bottom:6px",
                "font-size:1.8em;border:3px solid #000;border-radius:8px;display:inline-block;padding:2px 14px;"
                "margin-bottom:10px"))
            blocks[place] = f'<div><div class="keep outside" style="{style}">{contrast["acronym"]}</div></div>'
            continue
        if contrast["form"] != "full":
            blocks[place] = _render_short_mention(generator, contrast, language, label, place)
            continue
        title = generator.choice(_TITLES[language])
        if place == "header":
            style = generator.choice((
                "text-align:center;font-size:1.7em;margin-bottom:12px",
                "text-align:center;font-size:1.25em;border:2px solid #000;padding:8px;margin-bottom:12px",
                "text-align:right;font-size:.95em;margin-bottom:8px",
                "background:#e4e4e4;font-size:1.45em;padding:10px;margin-bottom:12px",
                "font-size:.85em;color:#444;margin-bottom:8px"))
            content = (f"{title}<br>" if generator.random() < 0.4 else "") + describe(authority, "<br>")
        elif place == "footer":
            style = "font-size:.82em;border-top:1px solid #999;padding-top:5px;margin-bottom:10px"
            content = f"{title}: {describe(authority, generator.choice((' · ', ' - ', ', ', ' | ')))}"
        elif place == "totals":
            style = generator.choice((
                "border:1px solid #444;padding:8px;margin-bottom:12px",
                "background:#f0f0f0;padding:8px;margin-bottom:12px;font-size:1.15em",
                "border-left:4px solid #000;padding-left:8px;margin-bottom:12px"))
            content = f"{title}<br>{describe(authority, '<br>')}"
        else:
            style = generator.choice((
                "border:2px solid #000;padding:16px;margin-bottom:14px;font-size:1.2em",
                "text-align:center;padding:24px 10px;margin-bottom:14px;font-size:1.4em",
                "background:#eee;padding:14px;margin-bottom:14px"))
            content = f"{title.upper()}<br>{describe(authority, '<br>')}"
            if maker and generator.random() < 0.5:
                content += f"<br><br>{maker_line}"
                is_maker_placed = True
        blocks[place] = f'<div class="keep outside" style="{style}">{content}</div>'
    if maker and not is_maker_placed:
        style = generator.choice(("font-size:.82em;color:#555;margin-bottom:8px", "font-size:1em;margin-bottom:10px",
                                  "font-size:.85em;text-align:right;margin-bottom:8px"))
        place = "maker_top" if generator.random() < 0.3 else "maker_bottom"
        blocks[place] = f'<div class="keep outside" style="{style}">{maker_line}</div>'
    return blocks
