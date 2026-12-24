"""Invented tax authorities, divided so that no authority name crosses splits."""

# The last two names of a list are reserved for validation.
_NAMES = {
    "es": ("Dirección de Impuestos y Aduanas de Fantasía", "Dirección de Tributos y Aduanas Imaginarias",
           "Dirección de Impuestos y Aduanas Ficticias", "Servicio de Impuestos Internos de Ensueño",
           "Servicio de Administración Tributaria de Cuento", "Agencia Estatal de Administración Tributaria Inventada",
           "Superintendencia de Aduanas y Tributos de Nube", "Administración Federal de Ingresos Imaginarios",
           "Dirección General de Impuestos Internos de Leyenda", "Unidad Administrativa Especial de Impuestos de Papel",
           "Secretaría de Hacienda de Villa Ficticia", "Dirección Nacional de Rentas de Fábula",
           "Servicio de Rentas Internas de Utopía", "Superintendencia Nacional de Tributación de Mito"),
    "en": ("Imaginary Revenue Service", "Storybook Tax and Customs Authority", "Department of Pretend Revenue",
           "Make-Believe Taxation Office", "Cloudland Revenue and Customs", "Fable County Tax Commission"),
    "fr": ("Direction Générale des Finances Imaginaires", "Administration Fiscale de Fable",
           "Service des Impôts des Nuages", "Trésor Public Fictif"),
    "de": ("Bundeszentralamt für Märchensteuern", "Finanzamt Fabeldorf", "Steuerverwaltung Wolkenland",
           "Zentralamt für Fantasieabgaben"),
    "it": ("Agenzia delle Entrate di Fiaba", "Ufficio Imposte Immaginarie", "Direzione Tributi delle Nuvole",
           "Amministrazione Fiscale Inventata"),
    "pt": ("Autoridade Tributária e Aduaneira de Fábula", "Receita Imaginária das Nuvens",
           "Direção de Impostos Inventados", "Secretaria da Fazenda Fictícia"),
}


def list_authority_names(language: str, split: str) -> tuple[str, ...]:
    """List the authority names one language may use in one split."""
    names = _NAMES[language]
    return names[-2:] if split == "validation" else names[:-2]
