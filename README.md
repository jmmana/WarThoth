<div align="center">

<h1 align="center"><img src="art/warthoth-logo.png" alt="" width="112" align="middle">&nbsp;WarThoth</h1>

### El motor open source de inteligencia documental para automatización empresarial.

Convierte facturas, órdenes de compra, recibos y documentos operativos en JSON validado, trazable y listo para integrar.

<p>
  <a href="https://github.com/jmmana/WarThoth/issues"><img alt="Roadmap" src="https://img.shields.io/badge/roadmap-en%20planificaci%C3%B3n-7C3AED"></a>
  <a href="https://github.com/jmmana/WarThoth/blob/main/LICENSE"><img alt="Licencia" src="https://img.shields.io/badge/licencia-Apache--2.0-3B82F6"></a>
  <a href="https://github.com/jmmana/WarThoth/blob/main/docs/ML-TRAINING.md"><img alt="Modelo" src="https://img.shields.io/badge/modelo-en%20estudio-F59E0B"></a>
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
  <a href="docs/COMPONENTS.md">15 componentes</a> ·
  <a href="#familia-de-modelos">Modelos</a> ·
  <a href="research/README.md">Investigación</a> ·
  <a href="research/RESULTS.md">Benchmark</a> ·
  <a href="#roadmap">Roadmap</a>
</p>

</div>

## Qué es WarThoth

WarThoth es una plataforma open source de inteligencia documental creada por WarlockCode. Está inspirada en Thoth, el dios egipcio de la escritura, el conocimiento y los registros.

Su objetivo es leer documentos empresariales y convertirlos en estructuras JSON confiables para contabilidad, compras, RPA, ERP, Excel, Power BI y aplicaciones propias.

WarThoth no será únicamente un OCR ni únicamente un modelo de machine learning. Será un producto completo:

- **WarThoth Engine:** ingestión, OCR, clasificación, extracción, normalización y validación.
- **WarThoth API:** interfaz REST para aplicaciones, ERP, RPA y automatizaciones.
- [**WarThoth Web**](app/web/README.md) para revisión colaborativa en el servidor de la empresa.
- [**WarThoth Desktop**](app/desktop/README.md) para procesamiento local en Windows, macOS y Linux.
- [**WarThoth Model**](#familia-de-modelos) agrupa las variantes previstas para extracción documental local.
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
flowchart TD
    A["Desktop, carpeta o CLI local"] --> B["WarThoth Engine"]
    C["Web, SDK o integraciones"] --> D["WarThoth API"]
    D --> B
    B --> E["Validación y reglas"]
    E --> F["JSON y evidencia"]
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

El objetivo de **Desktop** es instalar la aplicación, descargar o importar un modelo verificado y procesar archivos sin conexión. El instalador incluirá el motor. El usuario podrá trabajar sin instalar Python, Docker ni Ollama por separado.

| Necesidad | Componentes previstos |
| --- | --- |
| Leer archivos en el equipo | [Desktop](app/desktop/README.md) · [Administrador de modelos](docs/components/MODELS.md) · [CLI y carpetas](docs/components/CLI.md) |
| Revisar y aprobar en equipo | [Web](app/web/README.md) · [Editor visual de JSON](docs/components/EDITOR.md) · [Correcciones y aprendizaje](docs/components/CORRECTIONS.md) |
| Integrar aplicaciones y agentes | [Engine](engine/README.md) · [API REST](api/README.md) · [SDK](docs/components/SDK.md) · [MCP](docs/components/MCP.md) · [Webhooks](docs/components/NOTIFICATIONS.md) |
| Automatizar y distribuir | [UiPath, Excel y Power BI](docs/components/INTEGRATIONS.md) · [Docker](docs/components/DEPLOYMENT.md) · [Paquetes y pesos](docs/components/DISTRIBUTION.md) |
| Explorar con documentos ficticios | [Playground público](docs/components/PLAYGROUND.md) |

**[Guía de los 15 componentes](docs/COMPONENTS.md) · [Pruebas de aceptación](docs/ACCEPTANCE.md) · [Seguimiento en GitHub](https://github.com/jmmana/WarThoth/issues/24)**

## Modelo propio e investigación

Queremos entrenar un modelo compacto de WarThoth que lea documentos empresariales localmente, sin pagar por página. El primer estudio se centra en facturas en español. Las órdenes de compra se evaluarán con sus propias referencias.

**¿Qué pasa si dos productos tienen los impuestos intercambiados y el total cuadra?** Mediremos cuántas facturas se podrían procesar sin revisión y cuántas de las aceptadas tendrían errores como ese. La prueba incluirá formatos que el modelo no haya visto durante el entrenamiento.

~~~mermaid
flowchart TD
    A["Ejemplos de entrenamiento autorizados"] --> B["Varios modelos proponen campos"]
    A --> C["Referencias verificadas"]
    B --> D["Revisión de líneas e impuestos"]
    C --> D
    D --> E["Ajuste del modelo WarThoth"]
    E --> F["Evaluación sin docentes"]
    G["Facturas reservadas para prueba"] --> F
~~~

Compararemos [diez candidatos](research/MODELS.md) para elegir la base y los modelos que ayudarán a crear etiquetas. El Engine conservará la evidencia, ensamblará los perfiles JSON y comprobará los importes. La versión pública del experimento usará material apto para compartirse. El tamaño final del modelo está por determinar.

**[Protocolo](research/README.md) · [Borrador del artículo](research/MANUSCRIPT.md) · [Entrenamiento](docs/ML-TRAINING.md) · [Épica de investigación](https://github.com/jmmana/WarThoth/issues/16)**

## Familia de modelos

**WarThoth 0.9B será la primera candidata.** Queremos que una empresa pueda elegir una sola variante para su equipo y conservar el mismo contrato JSON al cambiar de modelo.

| Variante propuesta | Objetivo | Prioridad |
| --- | --- | --- |
| **WarThoth Nano** | Procesar documentos en CPU con poca memoria | Futura |
| **WarThoth 0.9B** | Equilibrar precisión, velocidad y memoria en equipos locales | Primer piloto |
| **WarThoth 2B** | Reconstruir tablas complejas y líneas que continúan en otra página | Futura |
| **WarThoth 4B** | Reducir errores críticos en documentos empresariales con varios impuestos y retenciones | Futura |

Los tamaños son objetivos aproximados. Aún no hay pesos publicados. El [plan de la familia](model/README.md) explica qué deberá demostrar cada variante en el benchmark.

## Benchmark

Cada prueba tendrá una ficha con datos, versión del modelo, equipo, resultado esperado, resultado observado, fallos y pasos para repetirla. **Todavía no hay mediciones propias publicadas.**

[Registro de resultados](research/RESULTS.md) · [Métricas y reglas](docs/BENCHMARK.md) · [Ficha de ejecución](docs/BENCHMARK-RUN.md)

## Roadmap

| Etapa | Resultado |
| --- | --- |
| Fundación | Producto, arquitectura y modelo canónico |
| Perfiles | Factura, compra, recibo, notas, remisión y cotización |
| Datos | Licencias, anotación, privacidad y dataset card |
| Modelo | Piloto de WarThoth 0.9B, comparación con los docentes y evaluación de futuras variantes |
| Engine | Ingestión, clasificación, extracción, normalización y validación |
| Interfaces | Carpetas, CLI, REST, Web y Desktop para Windows, macOS y Linux |
| Investigación | Evaluación independiente, artículo y publicación de materiales autorizados |
| Beta | Model card, benchmark, demo y paquete reproducible |

Consulta las [épicas y tareas](https://github.com/jmmana/WarThoth/issues).

## Estado del proyecto

**Fase de planificación y arquitectura.**

Todavía no se ha creado código de aplicación. Primero estamos definiendo los contratos, las estructuras JSON, los documentos, el modelo, la gobernanza de datos y las reglas de calidad.

## Estructura del repositorio

~~~text
engine/          Núcleo de procesamiento documental
api/              Frontera de la API REST
app/              Web y Desktop con revisión humana
schemas/          Contratos JSON versionados
model/            Model cards, checkpoints y evaluación
kaggle/           Experimentos con datos aptos para Kaggle
research/         Protocolo, modelos candidatos y manuscrito
art/              Logo y activos visuales
docs/             Arquitectura, perfiles, datos y roadmap
.github/          Plantillas de issues y pull requests
~~~

## Documentación

- [Guía de componentes](docs/COMPONENTS.md) y [pruebas de aceptación](docs/ACCEPTANCE.md)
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
