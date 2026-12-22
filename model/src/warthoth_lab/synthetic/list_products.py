"""Fictional product descriptions whose head nouns never cross splits."""

import functools
import itertools
import random

_COUNTS = {"train": 2000, "validation": 260, "test": 400}

# Each trade: head nouns per split, then qualities, sizes and presentations shared by all splits.
_TRADES = (
    {
        "train": ("Tubo", "Codo", "Tornillo", "Tuerca", "Arandela", "Bisagra", "Candado", "Varilla", "Lámina",
                  "Malla", "Cemento", "Pintura", "Brocha", "Lija", "Taladro", "Alicate", "Manguera", "Válvula"),
        "validation": ("Chazo", "Cerradura", "Espátula", "Sifón", "Estuco"),
        "test": ("Niple", "Remache", "Serrucho", "Flotador", "Soldadura", "Rodillo", "Grapa"),
        "quality": ("PVC", "galvanizado", "en acero inox.", "HG", "cobre", "tipo pesado", "presión RDE 21",
                    "sanitario", "zincado", "en aluminio", "antióxido", "ref. económica"),
        "size": ('1/2" x 6m', '3/4"', '1" x 3m', '2"', '4" x 6m', "3/8 x 1 1/2", "8mm", "10 x 50mm", "cal. 18",
                 "1,20 x 2,40m", "25 kg", "1/4 gl", "No. 120"),
        "presentation": ("x und", "caja x 100", "bolsa x 50", "paq. x 12", "rollo x 30m", "bulto", "cuñete 5 gl"),
    },
    {
        "train": ("Arroz", "Café", "Azúcar", "Harina", "Aceite", "Frijol", "Lenteja", "Panela", "Galletas",
                  "Chocolate", "Atún", "Sal", "Leche", "Queso", "Salsa", "Avena", "Gaseosa", "Jugo"),
        "validation": ("Garbanzo", "Vinagre", "Mermelada", "Cuajada", "Maizena"),
        "test": ("Arveja", "Mantequilla", "Sardina", "Cocoa", "Yogur", "Bocadillo", "Condimento"),
        "quality": ("premium", "tradicional", "integral", "extra", "selección especial", "light",
                    "deslactosado", "orgánico", "tipo exportación", "económico", "surtido", "de la región"),
        "size": ("500g", "x 1 kg", "250 gr", "x 2,5 kg", "900ml", "x 3000 cc", "x 1 lt", "x 5 lb", "125g",
                 "1.5L", "x 50 kg", "x 400 g"),
        "presentation": ("bolsa", "caja x 24", "paca x 25", "frasco", "lata", "display x 12", "und", "bulto"),
    },
    {
        "train": ("Resma", "Cuaderno", "Bolígrafo", "Lápiz", "Marcador", "Carpeta", "Sobre", "Grapadora",
                  "Tóner", "Papel", "Cinta", "Pegante", "Tijeras", "Calculadora", "Agenda", "Etiquetas"),
        "validation": ("Borrador", "Resaltador", "Perforadora", "Cartulina"),
        "test": ("Sacapuntas", "Plastilina", "Archivador", "Témpera", "Chinches", "Clips"),
        "quality": ("tamaño carta", "tamaño oficio", "cuadriculado", "punta fina", "color azul", "color negro",
                    "surtido", "ecológico", "plastificado", "genérico", "de oficina", "adhesivo"),
        "size": ("75 g/m2", "x 100 hojas", "0.7mm", "48mm x 100m", "A4", "1/8", "85A", "x 500 h", "12x19",
                 "21 x 28 cm", "No. 5", "200 hjs"),
        "presentation": ("und", "caja x 12", "paq. x 10", "blíster x 3", "resmilla", "docena", "set x 6"),
    },
    {
        "train": ("Guantes", "Jeringa", "Gasa", "Alcohol", "Tapabocas", "Algodón", "Suero", "Termómetro",
                  "Venda", "Catéter", "Jabón", "Detergente", "Desinfectante", "Escoba", "Trapero", "Toallas",
                  "Límpido", "Ambientador"),
        "validation": ("Curas", "Esparadrapo", "Cloro", "Recogedor", "Sonda"),
        "test": ("Bajalenguas", "Microporo", "Desengrasante", "Churrusco", "Suavizante", "Lanceta", "Cera"),
        "quality": ("nitrilo", "látex", "estéril", "antibacterial", "industrial", "biodegradable",
                    "aroma limón", "aroma lavanda", "desechable", "multiusos", "concentrado", "hipoalergénico"),
        "size": ("talla S", "talla M", "talla L", "5ml", "10 cc", "x 500 ml", "galón 3785ml", "x 20 lt",
                 '3" x 5 yd', "70%", "21G x 1 1/2", "x 1.000 g"),
        "presentation": ("caja x 100", "und", "paq. x 50", "frasco", "garrafa", "rollo", "sachet x 5", "bolsa"),
    },
    {
        "train": ("Cable", "Bombillo", "Interruptor", "Tomacorriente", "Breaker", "Canaleta", "Lámpara",
                  "Extensión", "Batería", "Teclado", "Mouse", "Monitor", "Router", "Disco", "Memoria"),
        "validation": ("Balasto", "Roseta", "Parlante", "Adaptador"),
        "test": ("Clavija", "Reflector", "Diadema", "Fusible", "Contactor", "Cargador"),
        "quality": ("LED", "luz fría", "luz cálida", "THHN", "doble polo", "inalámbrico", "USB", "encauchetado",
                    "de sobreponer", "de incrustar", "trifásico", "HDMI"),
        "size": ("12 AWG", "3x14", "9W", "18W E27", "20A", "110V", "220V", "1TB", "8GB DDR4", '24"',
                 "x 100m", "2x40A"),
        "presentation": ("und", "rollo", "caja x 10", "par", "kit x 4", "metro", "empaque x 2"),
    },
    {
        "train": ("Servicio", "Mantenimiento", "Asesoría", "Transporte", "Licencia", "Instalación",
                  "Capacitación", "Alquiler", "Diseño", "Reparación", "Consultoría", "Suscripción"),
        "validation": ("Auditoría", "Fumigación", "Calibración", "Interventoría"),
        "test": ("Soporte", "Acarreo", "Vigilancia", "Digitación", "Lavado", "Montaje"),
        "quality": ("preventivo", "correctivo", "mensual", "anual", "especializado", "urbano", "intermunicipal",
                    "contable", "técnico", "en sitio", "remoto", "básico"),
        "size": ("x 8 h", "x 40 horas", "periodo 03/2025", "cuota 2 de 6", "contrato No. 0457", "plan 12 meses",
                 "x 3 días", "fase 1", "sede 2", "OT-00981", "corte 15", "x 120 km"),
        "presentation": ("", "glb", "por hora", "por visita", "según cotización", "und"),
    },
)


@functools.cache
def _build_pool(split: str) -> tuple[str, ...]:
    """Draw the descriptions of one split, spread evenly over trades and nouns."""
    generator = random.Random(f"products:{split}")
    heads = [(noun, trade) for trade in _TRADES for noun in trade[split]]
    found: dict[str, None] = {}
    for noun, trade in itertools.cycle(heads):
        parts = [noun, generator.choice(trade["quality"]), generator.choice(trade["size"]),
                 generator.choice(trade["presentation"])]
        for position in (1, 3):
            if generator.random() < 0.3:
                parts[position] = ""
        text = " ".join(part for part in parts if part)
        draw = generator.random()
        if draw < 0.35:
            text = text.upper()
        elif draw < 0.42:
            text = f"{text} REF {generator.randrange(100, 99999):05d}"
        found[text] = None
        if len(found) == _COUNTS[split]:
            return tuple(found)


def list_products(split: str) -> list[str]:
    """List the product descriptions reserved for one split."""
    return list(_build_pool(split))
