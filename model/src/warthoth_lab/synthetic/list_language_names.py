"""Fictional company, street and product words of each language."""

# The last two creatures and the last two products of a language are reserved for test, the two before them for
# validation, so that neither names nor products cross splits.
_NAMES = {
    "es": {
        "pattern": "{kind} {creature} {trait} {suffix}",
        "kinds": ("Comercial", "Distribuidora", "Servicios", "Grupo", "Suministros", "Almacenes", "Taller"),
        "creatures": ("Unicornio", "Dragón", "Grifo", "Fénix", "Kraken", "Pegaso", "Duende", "Hidra", "Ogro", "Trol",
                      "Centauro", "Esfinge", "Sirena", "Golem"),
        "traits": ("Imaginario", "de Papel", "de Cuento", "Inventado", "de Nube", "de Leyenda"),
        "streets": ("Calle", "Avenida", "Camino"), "cities": ("Villa Ficticia", "Puerto Inventado", "San Ejemplo"),
        "products": (), "qualities": (), "sizes": (), "units": ("PZA", "UND", "CAJA", "KG", "HORA", "PAQ", "LT"),
    },
    "en": {
        "pattern": "{creature} {trait} {kind} {suffix}",
        "kinds": ("Trading", "Supplies", "Services", "Hardware", "Foods", "Logistics", "Consulting", "Stores"),
        "creatures": ("Unicorn", "Dragon", "Griffin", "Phoenix", "Kraken", "Pegasus", "Goblin", "Hydra", "Ogre",
                      "Troll", "Centaur", "Sphinx", "Mermaid", "Golem"),
        "traits": ("Paper", "Imaginary", "Storybook", "Pretend", "Cloud", "Make-Believe"),
        "streets": ("Sample Street", "Example Road", "Fiction Avenue", "Fable Lane"),
        "cities": ("Sampleton", "Port Example", "Fableville"),
        "products": ("Steel bolt", "Copper pipe", "Paint roller", "LED bulb", "Notebook", "Printer paper", "Desk lamp",
                     "Office chair", "Coffee beans", "Green tea", "Olive oil", "Work gloves", "Safety helmet",
                     "Website maintenance", "Consulting", "Garden hose", "Cable tie", "Shipping box", "Hand soap",
                     "Door hinge", "Battery", "Wireless mouse"),
        "qualities": ("heavy duty", "standard", "premium", "black", "white", "recycled", "economy", "Model B"),
        "sizes": ("1/2 in", "10 mm", "500 g", "pack of 12", "2 m", "large", "A4", "1 L"),
        "units": ("EA", "BOX", "KG", "HR", "PCS", "PK"),
    },
    "fr": {
        "pattern": "{kind} {creature} {trait} {suffix}",
        "kinds": ("Établissements", "Ateliers", "Comptoir", "Services", "Maison", "Fournitures"),
        "creatures": ("Licorne", "Dragon", "Griffon", "Phénix", "Kraken", "Pégase", "Lutin", "Hydre", "Ogre", "Troll",
                      "Centaure", "Sphinx", "Sirène", "Golem"),
        "traits": ("Imaginaire", "de Papier", "de Fable", "des Nuages", "Fictif"),
        "streets": ("rue de l'Exemple", "avenue de la Fable", "chemin Fictif"),
        "cities": ("Villefable", "Port-Exemple", "Saint-Fictif"),
        "products": ("Vis acier", "Tube cuivre", "Rouleau peinture", "Ampoule LED", "Cahier", "Papier imprimante",
                     "Lampe de bureau", "Chaise", "Café en grains", "Thé vert", "Huile d'olive", "Gants de travail",
                     "Casque", "Maintenance du site", "Conseil", "Tuyau d'arrosage", "Carton", "Savon", "Charnière",
                     "Pile"),
        "qualities": ("renforcé", "standard", "supérieur", "noir", "blanc", "recyclé", "économique"),
        "sizes": ("10 mm", "500 g", "lot de 12", "2 m", "grand", "A4", "1 L"), "units": ("U", "BTE", "KG", "H", "PCE"),
    },
    "de": {
        "pattern": "{creature} {trait} {kind} {suffix}",
        "kinds": ("Handel", "Technik", "Bedarf", "Werkstatt", "Logistik", "Dienste"),
        "creatures": ("Einhorn", "Drachen", "Greif", "Phönix", "Kraken", "Pegasus", "Kobold", "Hydra", "Oger", "Troll",
                      "Zentaur", "Sphinx", "Nixen", "Golem"),
        "traits": ("Papier", "Märchen", "Fantasie", "Wolken", "Muster"),
        "streets": ("Musterstraße", "Märchenweg", "Beispielallee"),
        "cities": ("Musterstadt", "Beispielhausen", "Fabeldorf"),
        "products": ("Stahlschraube", "Kupferrohr", "Farbrolle", "LED-Lampe", "Notizbuch", "Druckerpapier",
                     "Schreibtischlampe", "Bürostuhl", "Kaffeebohnen", "Grüner Tee", "Olivenöl", "Arbeitshandschuhe",
                     "Schutzhelm", "Webseitenpflege", "Beratung", "Gartenschlauch", "Versandkarton", "Seife",
                     "Scharnier", "Batterie"),
        "qualities": ("verstärkt", "Standard", "Premium", "schwarz", "weiß", "recycelt", "günstig"),
        "sizes": ("10 mm", "500 g", "12er-Pack", "2 m", "groß", "A4", "1 L"), "units": ("Stk", "Kart", "KG", "Std", "Pkg"),
    },
    "it": {
        "pattern": "{kind} {creature} {trait} {suffix}",
        "kinds": ("Ditta", "Officina", "Forniture", "Servizi", "Gruppo", "Magazzini"),
        "creatures": ("Unicorno", "Drago", "Grifone", "Fenice", "Kraken", "Pegaso", "Folletto", "Idra", "Orco", "Troll",
                      "Centauro", "Sfinge", "Sirena", "Golem"),
        "traits": ("Immaginario", "di Carta", "di Fiaba", "delle Nuvole", "Inventato"),
        "streets": ("Via dell'Esempio", "Viale della Fiaba", "Via Fittizia"),
        "cities": ("Villa Fittizia", "Porto Esempio", "Borgo Fiaba"),
        "products": ("Vite in acciaio", "Tubo di rame", "Rullo per pittura", "Lampadina LED", "Quaderno",
                     "Carta per stampante", "Lampada", "Sedia da ufficio", "Caffè in grani", "Tè verde",
                     "Olio d'oliva", "Guanti da lavoro", "Casco", "Manutenzione sito", "Consulenza", "Tubo da giardino",
                     "Scatola", "Sapone", "Cerniera", "Batteria"),
        "qualities": ("rinforzato", "standard", "extra", "nero", "bianco", "riciclato", "economico"),
        "sizes": ("10 mm", "500 g", "conf. da 12", "2 m", "grande", "A4", "1 L"), "units": ("PZ", "SC", "KG", "ORE", "NR"),
    },
    "pt": {
        "pattern": "{kind} {creature} {trait} {suffix}",
        "kinds": ("Comércio", "Oficina", "Armazéns", "Serviços", "Grupo", "Papelaria"),
        "creatures": ("Unicórnio", "Dragão", "Grifo", "Fénix", "Kraken", "Pégaso", "Duende", "Hidra", "Ogre", "Trol",
                      "Centauro", "Esfinge", "Sereia", "Golem"),
        "traits": ("Imaginário", "de Papel", "de Fábula", "das Nuvens", "Inventado"),
        "streets": ("Rua do Exemplo", "Avenida da Fábula", "Travessa Fictícia"),
        "cities": ("Vila Fictícia", "Porto Exemplo", "São Exemplo"),
        "products": ("Parafuso de aço", "Tubo de cobre", "Rolo de pintura", "Lâmpada LED", "Caderno",
                     "Papel de impressora", "Candeeiro", "Cadeira", "Café em grão", "Chá verde", "Azeite",
                     "Luvas de trabalho", "Capacete", "Manutenção do site", "Consultoria", "Mangueira", "Caixa",
                     "Sabonete", "Dobradiça", "Pilha"),
        "qualities": ("reforçado", "normal", "premium", "preto", "branco", "reciclado", "económico"),
        "sizes": ("10 mm", "500 g", "pack 12", "2 m", "grande", "A4", "1 L"), "units": ("UN", "CX", "KG", "HR", "PC"),
    },
}


def _select_split(words: tuple[str, ...], split: str) -> tuple[str, ...]:
    """Select the words reserved for one split."""
    return {"train": words[:-4], "validation": words[-4:-2], "test": words[-2:]}[split]


def list_language_names(language: str, split: str) -> dict:
    """List the words one language may use in one split."""
    names = _NAMES[language]
    return {**names, "creatures": _select_split(names["creatures"], split),
            "products": _select_split(names["products"], split)}
