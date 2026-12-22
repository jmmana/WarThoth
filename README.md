<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/logo-dark.svg">
  <img alt="WarThoth" src="docs/assets/logo-light.svg" width="420">
</picture>

### El motor open source de inteligencia documental para automatización empresarial.

Convierte facturas, órdenes de compra, recibos y documentos operativos en JSON validado, trazable y listo para integrar.

<p>
  <a href="https://github.com/jmmana/WarThoth/issues"><img alt="Roadmap" src="https://img.shields.io/badge/roadmap-en%20planificaci%C3%B3n-7C3AED"></a>
  <a href="https://github.com/jmmana/WarThoth/blob/main/LICENSE"><img alt="Licencia" src="https://img.shields.io/badge/licencia-Apache--2.0-3B82F6"></a>
  <a href="https://github.com/jmmana/WarThoth/blob/main/docs/ML-TRAINING.md"><img alt="Modelo" src="https://img.shields.io/badge/modelo-LayoutLMv3-F59E0B"></a>
  <a href="https://github.com/jmmana/WarThoth"><img alt="Creado por WarlockCode" src="https://img.shields.io/badge/creado%20por-WarlockCode-111827"></a>
</p>

<p>
  <strong>Español</strong> · <a href="README.en.md">English</a>
</p>

<p>
  <a href="#qué-es-warthoth">Qué es</a> ·
  <a href="#documentos-soportados">Documentos</a> ·
  <a href="#estructura-json">JSON</a> ·
  <a href="#arquitectura">Arquitectura</a> ·
  <a href="#roadmap">Roadmap</a>
</p>

</div>

## Qué es WarThoth

WarThoth es una plataforma open source de inteligencia documental creada por WarlockCode. Está inspirada en Thoth, el dios egipcio de la escritura, el conocimiento y los registros.

Su objetivo es leer documentos empresariales y convertirlos en estructuras JSON confiables para contabilidad, compras, RPA, ERP, Excel, Power BI y aplicaciones propias.

WarThoth no será únicamente un OCR ni únicamente un modelo de machine learning. Será un producto completo:

- **WarThoth Engine:** ingestión, OCR, clasificación, extracción, normalización y validación.
- **WarThoth API:** interfaz REST para aplicaciones, ERP, RPA y automatizaciones.
- **WarThoth App:** espacio visual para revisar y corregir resultados.
- **WarThoth Model:** modelos especializados entrenados y evaluados en Kaggle.
- **WarThoth Schemas:** contratos JSON versionados para múltiples documentos y perfiles.

~~~text
Documento → clasificación → OCR y comprensión visual → extracción
          → JSON seleccionado → validación → revisión humana si es necesario
~~~

## Por qué WarThoth

Las empresas reciben facturas, órdenes y soportes en PDF, imágenes, escaneos, correo electrónico o WhatsApp. El problema no es solamente leer el texto: es entender qué representa cada parte y entregarla de forma segura a otro sistema.

WarThoth separa conceptos que los OCR genéricos suelen mezclar:

- cabecera y detalle;
- impuestos por línea e impuestos globales;
- valores extraídos y valores calculados;
- proveedor, cliente, comprador, pagador y lugar de entrega;
- evidencia de origen y confianza;
- documento extraído, validado y aprobado.

## Documentos soportados

WarThoth está diseñado para manejar varias familias documentales, no solamente facturas.

| Familia | Uso principal | Datos principales | Estado |
| --- | --- | --- | --- |
| **Factura** | Cuentas por pagar, contabilidad e impuestos | Cabecera, detalle, impuestos, totales y pago | Primera prioridad |
| **Orden de compra** | Compras y abastecimiento | Comprador, proveedor, líneas solicitadas, entrega y condiciones | Primera prioridad |
| **Recibo** | Gastos y comprobantes de pago | Comercio, fecha, medio de pago, artículos y total pagado | Planificado |
| **Nota crédito** | Devoluciones y ajustes | Documento relacionado, motivo, líneas y valores ajustados | Planificado |
| **Nota débito** | Cargos adicionales y ajustes | Documento relacionado, motivo, cargos y nuevos valores | Planificado |
| **Remisión** | Inventario y recepción de mercancía | Entrega, cantidades recibidas, pendientes y destino | Planificado |
| **Cotización** | Comparación comercial y compras | Proveedor, vigencia, ofertas, líneas y condiciones | Planificado |
| **Estado de cuenta** | Conciliación y cartera | Movimientos, saldos, vencimientos y referencias | Futuro |
| **Contrato** | Compras y operaciones | Partes, vigencia, obligaciones, valores y cláusulas | Futuro |
| **Documento configurable** | Formularios empresariales | Campos y estructuras definidas por el usuario | Futuro |

Cada familia tiene su propio perfil JSON, pero todas comparten el contrato canónico de WarThoth.

## Perfiles JSON

Un documento puede generar varias vistas estructuradas sin ser procesado nuevamente:

| Perfil | Para quién sirve |
| --- | --- |
| **Canónico** | Contrato neutral y estable para todas las familias |
| **Factura** | Cabecera, detalle, impuestos, totales, pago y referencias |
| **Orden de compra** | Comprador, proveedor, líneas solicitadas, entrega y condiciones |
| **Recibo** | Comercio, artículos, pagos y total |
| **Contabilidad** | Bases, impuestos, cuentas sugeridas y conciliación |
| **Compras** | Proveedor, artículos, cantidades, precios y fechas |
| **DIAN** | Identificadores y conceptos orientados a documentos colombianos |
| **SAT** | Conceptos orientados a CFDI y documentos mexicanos |
| **Evidencia** | OCR, coordenadas, confianza, modelo y trazabilidad |

Los perfiles DIAN y SAT son mapeos de extracción. No representan certificación fiscal ni reemplazan la validación oficial de cada autoridad.

## Estructura JSON

El resultado principal de WarThoth será un documento canónico con esta estructura conceptual:

~~~json
{
  "document": {},
  "classification": {},
  "issuer": {},
  "receiver": {},
  "participants": [],
  "references": [],
  "header": {},
  "lines": [],
  "taxes": {
    "line": [],
    "header": []
  },
  "totals": {},
  "payment": {},
  "delivery": {},
  "evidence": {},
  "validation": {},
  "processing": {}
}
~~~

### Cabecera

La cabecera puede contener:

~~~json
{
  "number": "FV-001245",
  "series": "FV",
  "issue_date": "2026-12-22",
  "due_date": "2027-01-21",
  "currency": "COP",
  "exchange_rate": null,
  "purchase_order_reference": "OC-00078",
  "payment_method": "transfer",
  "payment_terms": "30 days",
  "subtotal": 6240000,
  "discount_total": 0,
  "charge_total": 0
}
~~~

### Detalle

Cada línea conserva su información comercial y fiscal:

~~~json
{
  "line_number": 1,
  "description": "Laptop empresarial",
  "product_code": "LAP-001",
  "quantity": 2,
  "unit": "unit",
  "unit_price": 3000000,
  "gross_amount": 6000000,
  "discount": 0,
  "taxable_base": 6000000,
  "taxes": [],
  "line_total": 6000000
}
~~~

### Impuestos

WarThoth separará los impuestos por línea de los impuestos aplicados o resumidos en la cabecera:

~~~json
{
  "taxes": {
    "line": [
      {
        "line_number": 1,
        "code": "IVA",
        "rate": 19,
        "taxable_base": 6000000,
        "amount": 1140000
      }
    ],
    "header": [
      {
        "code": "RET_IVA",
        "rate": 15,
        "taxable_base": 6240000,
        "amount": 936000,
        "withholding": true
      }
    ]
  }
}
~~~

### Totales y validación

WarThoth no reemplazará silenciosamente un valor extraído. Guardará lo que leyó, lo que calculó y la diferencia:

~~~json
{
  "totals": {
    "extracted_subtotal": 6240000,
    "calculated_subtotal": 6240000,
    "extracted_tax_total": 1185600,
    "calculated_tax_total": 1185600,
    "extracted_grand_total": 7425600,
    "calculated_grand_total": 7425600,
    "rounding_adjustment": 0,
    "reconciliation_status": "matched"
  },
  "validation": {
    "status": "validated",
    "requires_review": false,
    "checks": []
  }
}
~~~

### Evidencia y confianza

Los campos importantes conservarán su origen:

~~~json
{
  "evidence": {
    "invoice_number": {
      "page": 1,
      "text": "FV-001245",
      "bounding_box": [820, 110, 1040, 150],
      "confidence": 0.98,
      "source": "ocr-model"
    }
  }
}
~~~

Estados posibles:

- **extraído:** el modelo encontró un valor;
- **validado:** el valor pasó las reglas;
- **requiere revisión:** existe baja confianza o inconsistencia;
- **aprobado:** una persona confirmó el resultado;
- **fallido:** no fue posible producir un resultado confiable.

La especificación completa está en [docs/DOCUMENT-MODEL.md](docs/DOCUMENT-MODEL.md) y [docs/DOCUMENT-PROFILES.md](docs/DOCUMENT-PROFILES.md).

## Arquitectura

~~~mermaid
flowchart LR
    A["PDF, imagen o escaneo"] --> B["WarThoth Engine"]
    B --> C["OCR y modelo visual"]
    C --> D["Documento canónico"]
    D --> E["Perfiles JSON"]
    E --> F["API, carpeta, CLI o App"]
~~~

### WarThoth Engine

Será el núcleo compartido por todas las interfaces:

1. recibe e identifica el documento;
2. normaliza páginas e imagen;
3. ejecuta OCR con coordenadas;
4. clasifica la familia documental;
5. selecciona el perfil JSON;
6. ejecuta el modelo;
7. ensambla la estructura canónica;
8. valida esquema y matemáticas;
9. produce confianza, evidencia y estado de revisión.

### Formas de uso

- **Carpeta:** colocar documentos en una carpeta de entrada y recibir JSON y reportes.
- **CLI:** procesar un documento o lote desde la terminal.
- **API:** enviar documentos desde un ERP, RPA o aplicación.
- **App:** revisar visualmente el documento y aprobar o corregir el resultado.

## Modelo de machine learning

La primera línea base será OCR más **LayoutLMv3**, ajustado para:

- clasificar familias documentales;
- extraer campos semánticos;
- agrupar líneas;
- identificar impuestos por línea y cabecera;
- reconocer campos de perfiles DIAN y SAT.

El modelo no generará libremente el JSON final. El Engine ensamblará el JSON y aplicará validaciones determinísticas.

El entrenamiento y la evaluación se documentarán en Kaggle con datasets licenciados, datos sintéticos y separación estricta entre plantillas de entrenamiento y prueba.

Consulta [docs/ML-TRAINING.md](docs/ML-TRAINING.md).

## Roadmap

| Etapa | Resultado |
| --- | --- |
| Fundación | Producto, arquitectura y modelo canónico |
| Perfiles | Factura, compra, recibo, notas, remisión y cotización |
| Datos | Licencias, anotación, privacidad y dataset card |
| Modelo | Línea base LayoutLMv3 y evaluación pública en Kaggle |
| Engine | Ingestión, clasificación, extracción, normalización y validación |
| Interfaces | Carpeta, CLI, API y App de revisión |
| Beta | Model card, benchmark, demo y paquete reproducible |

Consulta las [15 épicas y tareas](https://github.com/jmmana/WarThoth/issues).

## Estado del proyecto

**Fase de planificación y arquitectura.**

Todavía no se ha creado código de aplicación. Primero estamos definiendo los contratos, las estructuras JSON, los documentos, el modelo, la gobernanza de datos y las reglas de calidad.

## Estructura del repositorio

~~~text
engine/          Núcleo de procesamiento documental
api/              Frontera de la API REST
app/              Aplicación de revisión humana
schemas/          Contratos JSON versionados
model/            Model cards, checkpoints y evaluación
kaggle/           Entrenamiento y benchmarks
art/              Logo y activos visuales
docs/             Arquitectura, perfiles, datos y roadmap
.github/          Plantillas de issues y pull requests
~~~

## Documentación

- [Definición del producto](docs/PRODUCT.md)
- [Arquitectura](docs/ARCHITECTURE.md)
- [Modelo documental](docs/DOCUMENT-MODEL.md)
- [Perfiles JSON](docs/DOCUMENT-PROFILES.md)
- [Entrenamiento ML](docs/ML-TRAINING.md)
- [Gobernanza del dataset](docs/DATASET-GOVERNANCE.md)
- [Benchmark](docs/BENCHMARK.md)
- [Seguridad](docs/SECURITY.md)
- [Modelo de amenazas](docs/THREAT_MODEL.md)
- [Configuración](docs/CONFIGURATION.md)
- [Roadmap](docs/ROADMAP.md)

## Contribuir

- ⭐ Da una estrella si quieres una alternativa open source para automatización documental.
- Revisa las [épicas](https://github.com/jmmana/WarThoth/issues) antes de abrir una propuesta.
- Ayuda con referencias de campos DIAN y SAT.
- Propón datasets licenciados y metodologías de evaluación.
- Sugiere nuevas familias documentales o perfiles JSON.

Lee [CONTRIBUTING.md](CONTRIBUTING.md) y [AGENTS.md](AGENTS.md).

## Licencia

[Apache License 2.0](LICENSE). WarThoth es creado por [WarlockCode](https://warlockcode.com) para permanecer abierto y reutilizable.

## Creado por WarlockCode

<div align="center">

<a href="https://github.com/jmmana"><img alt="GitHub" src="https://img.shields.io/badge/GitHub-jmmana-181717?logo=github"></a>
<a href="https://www.linkedin.com/in/jmmana/"><img alt="LinkedIn" src="https://img.shields.io/badge/LinkedIn-Juan%20Manuel-0A66C2?logo=linkedin"></a>
<a href="https://warlockcode.com"><img alt="WarlockCode" src="https://img.shields.io/badge/WarlockCode-sitio-7C3AED"></a>

</div>
