<div align="center">

<h1 align="center"><img src="art/warthoth-logo.png" alt="" width="112" align="middle">&nbsp;WarThoth</h1>

### De facturas, órdenes de compra y recibos a JSON verificable.

Una sola estructura para integrar documentos de distintos proveedores en tu ERP. WarThoth busca conservar la evidencia de cada importe y comprobar los impuestos línea por línea.

<!-- jmmana/.github · Showcase · badges/snippet.md -->
<a href="https://github.com/jmmana/WarThoth/blob/main/README.md#factura-de-ejemplo"><img alt="Factura de ejemplo" src="https://raw.githubusercontent.com/jmmana/WarThoth/badges/button-invoice-example-es.svg" height="36"></a>
<a href="https://github.com/jmmana/WarThoth/blob/main/docs/HUGGING-FACE.md"><img alt="Plan de Hugging Face" src="https://raw.githubusercontent.com/jmmana/WarThoth/badges/button-hugging-face-plan-es.svg" height="36"></a>
<a href="https://github.com/jmmana/WarThoth/blob/main/docs/BENCHMARK.md"><img alt="Benchmark" src="https://raw.githubusercontent.com/jmmana/WarThoth/badges/button-benchmark-es.svg" height="36"></a>

[![Estado](https://img.shields.io/badge/estado-modelo%20en%20entrenamiento-7C3AED)](docs/VERSIONS.md)
[![Licencia](https://img.shields.io/badge/licencia-Apache--2.0-2563EB)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/jmmana/WarThoth?logo=github)](https://github.com/jmmana/WarThoth/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/jmmana/WarThoth)](https://github.com/jmmana/WarThoth/issues)
[![Patrocinar a Juan Castillo en GitHub](https://img.shields.io/badge/Patrocinar-db61a2?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/jmmana)

**Español** · [English](README.en.md)

[Documentos](#documentos-soportados) · [JSON](#estructura-json) · [Arquitectura](#arquitectura) · [Modelos](#familia-de-modelos) · [Investigación](research/README.md) · [Roadmap](#roadmap)

</div>

---

> **Modelo en entrenamiento.** Hay dos versiones terminadas y la v0.3 se está entrenando. El [motor](engine/README.md) ya convierte PDF, fotos y XML en JSON en pruebas locales. Aún no hay instaladores ni pesos para descargar. [Qué tiene cada versión](docs/VERSIONS.md) · [Resultados](research/RESULTS.md)

## Factura de ejemplo

**¿Aprobarías una factura si el total cuadra, pero el IVA de dos productos está intercambiado?** Este ejemplo ficticio muestra el error que queremos detectar antes de enviar una factura a contabilidad.

| Factura F-00017 · COP | Base | Tarifa | IVA correcto | IVA leído por error |
| --- | ---: | ---: | ---: | ---: |
| Producto A · 2 × 50.000 | 100.000 | 19 % | 19.000 | 2.500 |
| Producto B · 1 × 50.000 | 50.000 | 5 % | 2.500 | 19.000 |
| **Total** | **150.000** | | **21.500** | **21.500** |

En ambos casos el total es **171.500 COP**. El sistema debería señalar las dos líneas y conservar la lectura original para que un revisor pueda contrastarla con la imagen.

~~~json
{
  "header": { "number": "F-00017", "currency": "COP" },
  "totals": { "extracted_grand_total": 171500, "calculated_grand_total": 171500 },
  "validation": {
    "status": "needs_review",
    "requires_review": true,
    "checks": [
      { "line_number": 1, "field": "tax", "extracted": 2500, "expected": 19000 },
      { "line_number": 2, "field": "tax", "extracted": 19000, "expected": 2500 }
    ]
  }
}
~~~

Fragmento ilustrativo de la respuesta esperada. [Ver los casos F1, F2 y O1](docs/ACCEPTANCE.md) · [Ver el JSON con los impuestos correctos](#estructura-json)

## Qué es WarThoth

WarThoth es un proyecto de inteligencia documental de [WarlockCode](https://warlockcode.com). Toma su nombre de Thoth, dios egipcio de la escritura y el conocimiento. Su objetivo es que contabilidad, compras y automatización puedan integrar una misma estructura JSON aunque cambie el formato del proveedor.

| Si quieres… | Empieza por… | Dónde se procesaría el documento |
| --- | --- | --- |
| Trabajar sin conexión | [Desktop](app/desktop/README.md) para Windows, macOS y Linux | En tu equipo, con el modelo instalado |
| Automatizar una carpeta | [CLI y lotes](docs/components/CLI.md) | En el equipo o el servidor configurado |
| Revisar y aprobar en equipo | [Web](app/web/README.md) | En el servidor de la organización |
| Integrar tu ERP o robot | [API REST](api/README.md) y [SDK](docs/components/SDK.md) | En el servicio que autorices |

## Hugging Face

**Hugging Face alojará los pesos publicados.** El plan es descargar el modelo una vez y ejecutar la lectura dentro de tu equipo o servidor. Desktop incluirá el motor y sus dependencias. Podrás trabajar sin instalar Python, Ollama o Docker por separado.

~~~mermaid
flowchart TD
    A["GitHub · versión y huellas"] --> C["Verificar el paquete"]
    B["Hugging Face · pesos"] --> C
    D["Paquete sin conexión"] --> C
    C -->|Compatible| E["Modelo instalado"]
    C -->|Fallo| I["Conservar versión anterior"]
    E --> F["Engine local"]
    G["Tus PDF y fotos"] --> F
    F --> H["JSON y evidencias locales"]
~~~

La descarga del modelo y el envío de documentos son operaciones independientes. En modo local, las facturas permanecen en tu equipo. En una red aislada se podrá importar el paquete completo.

**Estado de la conexión** · El identificador del repositorio de pesos y su revisión están pendientes. El botón superior lleva al plan de instalación.

[Publicar e instalar desde el Hub](docs/HUGGING-FACE.md) · [Configuración](docs/CONFIGURATION.md) · [Administrador de modelos](docs/components/MODELS.md) · [Tarea #35](https://github.com/jmmana/WarThoth/issues/35)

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

Estas familias forman parte del plan. Cada una tendrá su JSON con las mismas reglas.

## Un solo JSON para todos los países

Quien envía la factura puede decir el país (`CO`, `MX`…), o dejar que se detecte. La parte común es siempre igual. Lo que solo existe en un país va aparte, en `country_fields`: por ejemplo, el CUFE solo aparece en facturas de Colombia. Lo que no se pudo leer queda `null`; nunca se inventa.

Hoy solo Colombia tiene campos propios registrados, y se leen del XML electrónico, todavía no de un PDF o una foto. Añadir otro país es añadir su lista de campos y facturas de ejemplo para probarla. Esto no representa certificación fiscal ni reemplaza la validación de cada autoridad.

## Estructura JSON

Este es el ejemplo F1 con los importes correctos, en el [formato 1.0](schemas/invoice/README.md) que devuelve el Engine. La decisión y los motivos de revisión van fuera de `invoice`. El CUFE y la resolución son inventados.

<details>
<summary><strong>Factura F-00017 · cabecera, detalle, impuestos y campos del país</strong></summary>

~~~json
{
  "schema_version": "1.0",
  "country": "CO",
  "document_type": "invoice",
  "number": "F-00017",
  "issue_date": "2026-12-22",
  "due_date": null,
  "currency": "COP",
  "purchase_order_reference": null,
  "issuer": {
    "name": "Proveedor Ejemplo",
    "tax_id": "999999999"
  },
  "receiver": {
    "name": "Cliente Ejemplo",
    "tax_id": null
  },
  "lines": [
    {
      "line_number": null,
      "product_code": "A",
      "description": "Producto A",
      "quantity": "2",
      "unit": null,
      "unit_price": "50000",
      "discount": null,
      "taxable_base": "100000",
      "total": "119000",
      "taxes": [
        {
          "type": "vat",
          "name": "IVA",
          "rate": "19",
          "taxable_base": "100000",
          "amount": "19000"
        }
      ]
    },
    {
      "line_number": null,
      "product_code": "B",
      "description": "Producto B",
      "quantity": "1",
      "unit": null,
      "unit_price": "50000",
      "discount": null,
      "taxable_base": "50000",
      "total": "52500",
      "taxes": [
        {
          "type": "vat",
          "name": "IVA",
          "rate": "5",
          "taxable_base": "50000",
          "amount": "2500"
        }
      ]
    }
  ],
  "taxes": [
    {
      "type": "vat",
      "name": "IVA",
      "rate": "19",
      "taxable_base": "100000",
      "amount": "19000"
    },
    {
      "type": "vat",
      "name": "IVA",
      "rate": "5",
      "taxable_base": "50000",
      "amount": "2500"
    }
  ],
  "totals": {
    "subtotal": "150000",
    "discount": null,
    "charges": null,
    "tax": "21500",
    "withholding": null,
    "total": "171500"
  },
  "country_fields": {
    "cufe": "000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000",
    "dian_resolution": "99999999999999"
  }
}
~~~

</details>

<details>
<summary><strong>Orden OC-00008 · comprador, entrega y cantidades solicitadas</strong></summary>

~~~json
{
  "document": { "family": "purchase_order", "profile": "procurement" },
  "header": { "number": "OC-00008", "currency": "COP" },
  "participants": [
    { "role": "buyer", "name": "Cliente Ejemplo" },
    { "role": "supplier", "name": "Proveedor Ejemplo" }
  ],
  "delivery": { "requested_date": "2027-01-15", "destination": "Bodega A" },
  "lines": [
    { "line_number": 1, "product_code": "A", "requested_quantity": 2, "unit_price": 50000 }
  ],
  "totals": { "extracted_grand_total": 100000 }
}
~~~

</details>

<details>
<summary>Ver la estructura canónica común</summary>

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

</details>

Los ejemplos son ficticios. El diseño distingue datos ausentes, ilegibles, derivados, no aplicables y sin soporte. Cada revisión debe conservar la confianza disponible, la evidencia del original y las versiones del modelo, el esquema y el perfil.

[Contrato documental](docs/DOCUMENT-MODEL.md) · [Perfiles JSON](docs/DOCUMENT-PROFILES.md) · [Editor visual](docs/components/EDITOR.md)

## Arquitectura

El [Engine](engine/README.md) aplicará las mismas reglas en las dos rutas. El proceso local puede trabajar sin servidor. La Web y las integraciones pasarán por la API de la organización.

~~~mermaid
flowchart TD
    A["Desktop · CLI · carpetas"] --> C["Engine local"]
    B["Web · ERP · SDK"] --> D["API REST"]
    D --> E["Engine del servidor"]
    C --> F{"¿Cumple las reglas?"}
    E --> F
    F -->|Sí| G["Aplicar política de entrega"]
    F -->|No| H["Revisar con evidencia"]
    H --> I["Corregir y validar"]
    I --> F
    G --> J["JSON autorizado"]
~~~

Cada entorno conserva su propia copia de los documentos. El diagrama representa las decisiones comunes a ambos. [Arquitectura y estados](docs/ARCHITECTURE.md) · [Configuración](docs/CONFIGURATION.md)

### Formas de uso

| Necesidad | Componentes previstos |
| --- | --- |
| Leer archivos en el equipo | [Desktop](app/desktop/README.md) · [Administrador de modelos](docs/components/MODELS.md) · [CLI y carpetas](docs/components/CLI.md) |
| Revisar y aprobar en equipo | [Web](app/web/README.md) · [Editor visual de JSON](docs/components/EDITOR.md) · [Correcciones y aprendizaje](docs/components/CORRECTIONS.md) |
| Integrar aplicaciones y agentes | [Engine](engine/README.md) · [API REST](api/README.md) · [SDK](docs/components/SDK.md) · [MCP](docs/components/MCP.md) · [Webhooks](docs/components/NOTIFICATIONS.md) |
| Automatizar y distribuir | [UiPath, Excel y Power BI](docs/components/INTEGRATIONS.md) · [Docker](docs/components/DEPLOYMENT.md) · [Paquetes y pesos](docs/components/DISTRIBUTION.md) |
| Explorar con documentos ficticios | [Playground público](docs/components/PLAYGROUND.md) |

**[Guía de los 15 componentes](docs/COMPONENTS.md) · [Pruebas de aceptación](docs/ACCEPTANCE.md) · [Seguimiento en GitHub](https://github.com/jmmana/WarThoth/issues/24)**

## Modelo propio e investigación

El primer estudio evaluará facturas en español de emisores y plantillas desconocidos. Compararemos [diez candidatos](research/MODELS.md) para elegir una base compacta y varios modelos docentes. La selección dependerá de la calidad por línea, el coste de ejecución y los permisos de distribución.

**Fuentes de datos.** Consulta el [índice de los 35 países de América](research/AMERICAS.md), las [47 fuentes latinoamericanas](research/LATAM.md) y las [37 referencias internacionales](research/DATASETS.md). Las fichas distinguen fotos, escaneos, PDF y simulaciones, e indican qué campos se pueden comprobar. Cada uso requiere revisar los permisos.

~~~mermaid
flowchart TD
    A["Documentos autorizados"] --> B["Separar por emisor y plantilla"]
    B --> C["Entrenamiento"]
    C --> D["Propuestas de docentes"]
    C --> E["Anotación humana y XML si existe"]
    D --> F["Verificar campos y filas"]
    E --> F
    F --> G["Ajustar WarThoth"]
    B --> H["Prueba reservada e independiente"]
    G --> I["Evaluar sin docentes"]
    H --> I
~~~

El XML ayudará a comprobar los campos visibles cuando esté disponible. La prueba visual también incluirá fotos sin XML. Mantendremos separados el [experimento abierto en Kaggle](kaggle/README.md) y los datos y pesos de acceso restringido. Las órdenes de compra tendrán su propia evaluación.

[Protocolo](research/README.md) · [Borrador del artículo](research/MANUSCRIPT.md) · [Entrenamiento](docs/ML-TRAINING.md) · [Épica de investigación](https://github.com/jmmana/WarThoth/issues/16)

## Familia de modelos

**WarThoth 0.9B es la primera.** Es un ajuste fino de [GLM-OCR](https://huggingface.co/zai-org/GLM-OCR), un modelo abierto. Queremos que una empresa pueda elegir una sola variante para su equipo y conservar el mismo contrato JSON al cambiar de modelo.

| Variante propuesta | Objetivo | Prioridad |
| --- | --- | --- |
| **WarThoth Nano** | Procesar documentos en CPU con poca memoria | Futura |
| **WarThoth 0.9B** | Equilibrar precisión, velocidad y memoria en equipos locales | [v0.2 terminada, v0.3 en entrenamiento](docs/VERSIONS.md) |
| **WarThoth 2B** | Reconstruir tablas complejas y líneas que continúan en otra página | Futura |
| **WarThoth 4B** | Reducir errores críticos en documentos empresariales con varios impuestos y retenciones | Futura |

Los tamaños son objetivos aproximados. Aún no hay pesos publicados. El [plan de la familia](model/README.md) explica qué deberá demostrar cada variante en el benchmark.

## Benchmark

**¿Qué proporción de documentos podría procesarse sin intervención humana sin superar un límite de errores críticos?** Mediremos cobertura y riesgo de aceptación junto con la exactitud de líneas e impuestos, latencia y memoria. Cada prueba tendrá una ficha reproducible, incluidos los fallos. Las cifras de los fabricantes se distinguirán de los resultados propios.

[Registro de resultados](research/RESULTS.md) · [Métricas y reglas](docs/BENCHMARK.md) · [Ficha de ejecución](docs/BENCHMARK-RUN.md)

## Roadmap

| Trabajo | Estado y evidencia |
| --- | --- |
| Producto y contratos | [15 especificaciones](docs/COMPONENTS.md) y [pruebas previstas](docs/ACCEPTANCE.md) documentadas |
| Datos y entrenamiento | [v0.1 y v0.2 medidas, v0.3 en entrenamiento](docs/VERSIONS.md). La v0.2 cumplió 3 de sus 6 metas |
| Motor | [Lectura de PDF, fotos, XML y carpetas, con API local](engine/README.md), en pruebas |
| Aplicaciones e integraciones | [Plan de implementación](https://github.com/jmmana/WarThoth/issues/24) |
| Paquetes y modelos | [Distribución planificada](docs/components/DISTRIBUTION.md) en Hugging Face, PyPI, npm y NuGet |
| Beta pública | [Criterios de lanzamiento](https://github.com/jmmana/WarThoth/issues/1) pendientes |

[Hoja de ruta completa](docs/ROADMAP.md) · [Tareas abiertas](https://github.com/jmmana/WarThoth/issues) · [Historial de cambios](CHANGELOG.md)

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
.github/          Plantillas y presentación de la portada
~~~

## Documentación

- [Guía de componentes](docs/COMPONENTS.md) y [pruebas de aceptación](docs/ACCEPTANCE.md)
- [Definición del producto](docs/PRODUCT.md)
- [Arquitectura](docs/ARCHITECTURE.md)
- [Modelo documental](docs/DOCUMENT-MODEL.md)
- [Perfiles JSON](docs/DOCUMENT-PROFILES.md)
- [Versiones del modelo y qué es un peso](docs/VERSIONS.md)
- [Entrenamiento ML](docs/ML-TRAINING.md)
- [Gobernanza del dataset](docs/DATASET-GOVERNANCE.md)
- [Benchmark](docs/BENCHMARK.md)
- [Seguridad](docs/SECURITY.md)
- [Modelo de amenazas](docs/THREAT_MODEL.md)
- [Configuración](docs/CONFIGURATION.md) y [Hugging Face](docs/HUGGING-FACE.md)
- [Roadmap](docs/ROADMAP.md)

## Contribuir

[Haz una pregunta](https://github.com/jmmana/WarThoth/discussions/categories/q-a) · [Propón una idea](https://github.com/jmmana/WarThoth/discussions/categories/ideas) · [Guía de ayuda](.github/SUPPORT.md) · [Patrocina a Juan Castillo](https://github.com/sponsors/jmmana)

Puedes revisar el [caso de la factura](docs/ACCEPTANCE.md), proponer fuentes con licencia clara o ayudar a definir qué campos necesita cada país. Consulta las [tareas](https://github.com/jmmana/WarThoth/issues), la [guía de contribución](CONTRIBUTING.md) y las [reglas del repositorio](AGENTS.md). Si te interesa seguir el proyecto, puedes darle una estrella en GitHub.

## Seguridad

Usa documentos ficticios en ejemplos públicos. Evita adjuntar facturas de clientes, identificadores fiscales, credenciales o capturas con datos personales. [Seguridad](docs/SECURITY.md) · [Gobernanza de datos](docs/DATASET-GOVERNANCE.md)

## Licencia

[Apache 2.0](LICENSE) para el repositorio. Las fuentes de datos y los modelos tendrán sus respectivas licencias. Un proyecto de [WarlockCode](https://warlockcode.com).

## Autor

<div align="center">

<a href="https://www.linkedin.com/in/jmmana/"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jmmana/WarThoth/badges/author-dark-es.svg"><img alt="Hecho por Juan Manuel Castillo Pinto" src="https://raw.githubusercontent.com/jmmana/WarThoth/badges/author-light-es.svg"></picture></a>

<a href="https://www.linkedin.com/in/jmmana/"><img alt="LinkedIn" src="https://raw.githubusercontent.com/jmmana/WarThoth/badges/linkedin-es.svg" height="36"></a>
<a href="https://wa.me/573502732433?text=Hola%20Juan%2C%20vi%20WarThoth%20en%20GitHub"><img alt="WhatsApp" src="https://raw.githubusercontent.com/jmmana/WarThoth/badges/whatsapp-es.svg" height="36"></a>
<a href="https://t.me/WarlockJuan"><img alt="Telegram" src="https://raw.githubusercontent.com/jmmana/WarThoth/badges/telegram-es.svg" height="36"></a>
<a href="mailto:jmmana@gmail.com"><img alt="jmmana@gmail.com" src="https://raw.githubusercontent.com/jmmana/WarThoth/badges/email-es.svg" height="36"></a>
<a href="https://warlockcode.com"><img alt="warlockcode.com" src="https://raw.githubusercontent.com/jmmana/WarThoth/badges/website-es.svg" height="36"></a>

</div>
