# WarThoth Engine

**Especificación propuesta** · [#8](https://github.com/jmmana/WarThoth/issues/8) · [15 componentes](../docs/COMPONENTS.md) · [Pruebas de aceptación](../docs/ACCEPTANCE.md) · [Seguridad](../docs/SECURITY.md)

El Engine concentra la extracción y las reglas. El objetivo es que la misma entrada, modelo, versión de reglas y configuración produzcan resultados equivalentes por escritorio, carpeta, Web y API. Evaluaremos Python y PyTorch como base. Cada adaptador declarará su motor de ejecución y sus dependencias.

## Qué funciona hoy

Primera versión local del Engine: un archivo, una carpeta o una API en este equipo. Para PDF e imágenes usa el modelo que se indique. Los de WarThoth son ajustes finos de GLM-OCR y sus pesos no están publicados: [resultados medidos](../research/RESULTS.md). Los XML DIAN (factura, nota crédito, nota débito o `AttachedDocument`), sueltos o en un ZIP con su PDF, se leen directamente, sin modelo.

Instalación, desde `engine/` (con `transformers` en lugar de `api`, o ambos, para usar un modelo):

```sh
uv venv && uv pip install -e '.[api]'
```

```sh
# Un archivo
.venv/bin/python -m warthoth_engine factura.xml --output resultado.json
# Una carpeta (--watch para seguir vigilando)
.venv/bin/python -m warthoth_engine folder ENTRADA SALIDA --model xiaomi-ocr-0
# API local, solo en 127.0.0.1
.venv/bin/python -m warthoth_engine serve --model xiaomi-ocr-0
curl -H "Authorization: Bearer $(cat ~/.warthoth/api-token)" -F file=@factura.xml http://127.0.0.1:8765/v1/extractions
```

Modelos instalados: `python -m warthoth_engine.models install CARPETA --name warthoth-invoice --version 0.1.0 --base glm-ocr`, después `activate warthoth-invoice 0.1.0`, y se usa con `--model active`. `rollback` vuelve al anterior.

Opciones de lector: `--model NOMBRE` (con `--adapter DIR` y `--can-download`) o `--replay respuesta.json` para probar sin modelo. Sin lector solo se leen XML. Las decisiones son `accepted`, `needs_review` y `failed`; `metadata.source` indica `xml` o `pages`.

- **ZIP DIAN:** un solo XML y, si viene, su PDF (`metadata.pdf_name`; el PDF no se lee ni se compara). Todo en memoria. Se rechaza con código propio: más de 10 entradas, más de 50 MiB expandidos, ZIP anidado, rutas que salen del paquete, cifrado, sin XML o con varios XML (`several_xml`). Varios PDF dan `needs_review`.
- **Un solo formato:** el resultado trae `decision`, `reasons`, `failure`, `invoice` y `metadata`. `invoice` es igual para [todos los países](../schemas/invoice/README.md).
- **País:** opcional, con `--country CO` o el campo `country` de la API. Sin él se detecta por el XML o la moneda; si no se puede, queda `null`. Lo propio del país va en `country_fields` (hoy solo CO: `cufe`, `cude`, `dian_resolution`). Si el país declarado no coincide con la factura, la decisión es `needs_review` con el motivo `country_mismatch`.

- **Carpeta:** escribe `SALIDA/<ruta relativa>.json` y `SALIDA/batch-report.{json,csv}` con el recuento por decisión. Omite lo ya procesado con el mismo contenido y configuración; el mismo contenido con otro nombre es `duplicate`. Los fallos del modelo o la máquina se intentan hasta `--maximum-attempts` veces (2) por ejecución. Sale con 1 si hubo fallos, 3 si hay revisiones y 0 en otro caso.
- **Procesados y errores:** sin `--processed DIR` / `--errors DIR` los originales no se tocan. Con ellos se mueven sin cambiar su contenido ni sobrescribir (`-2`, `-3`, ...); un documento nuevo con un nombre ya usado obtiene `<nombre>-2.json`. Sin modelo, el archivo se queda en la entrada.
- **API:** `GET /v1/health` y `POST /v1/extractions` (un campo `file` y, opcional, `country`), ambos con token. El token se crea al primer arranque con permisos 600. 200 para `accepted` y `needs_review`; 4xx para archivos no válidos; 503 sin modelo o con la cola llena (una ejecución y cuatro en espera).

Pendiente:

- Modelo entrenado, evaluación de exactitud y calibración de confianza.
- Sin evidencia por campo, coordenadas, `/v1/jobs`, idempotencia ni los demás recursos de la [API propuesta](../api/README.md).
- Sin límite de tiempo por documento ni aislamiento del decodificador en otro proceso.
- XML: no se verifica la firma ni el CUFE, y un valor con formato inválido queda vacío sin motivo propio (solo lo detectan las comprobaciones). Las advertencias del lector van en `metadata.reading_warnings` y no cambian la decisión. En PDF e imágenes todavía no se leen los campos propios del país.
- Carpeta: sin reservas entre procesos; use un solo proceso por carpeta de salida.

El resto de este documento es la especificación propuesta.

## Contrato de una operación

| Entrada | Tratamiento |
| --- | --- |
| Documento | Un PDF de una o más páginas, PNG o JPEG. Validar formato real, tamaño, píxeles, páginas y límites de tiempo antes de procesar. |
| Contexto | Identidad y espacio de trabajo, identificador de operación y permisos. En local se limita al usuario del sistema. |
| Intención | Familia automática o explícita, idioma sugerido, país y uno o más perfiles versionados compatibles. |
| Configuración resuelta | Fijar modelo, revisión de pesos, OCR, normalización, esquema, límites y tolerancias al aceptar el trabajo. Conservar una huella de esa configuración. |

Un lote agrupa operaciones independientes. Una entrada con varias facturas sin separación inequívoca exige revisión. La asociación de ZIP y XML para preparar entrenamiento se rige por el [protocolo de investigación](../research/README.md#entrenamiento-con-y-sin-xml). La entrada operativa inicial exige documentos individuales. Un ZIP de entrenamiento nunca se abre automáticamente en producción.

## Flujo de extracción

1. Identificar el archivo, conservar el original en su entorno y crear un espacio temporal aislado. Detectar repeticiones dentro de la organización considerando documento, configuración e intención.
2. Medir orientación, recortes y legibilidad. Normalizar sin perder la transformación inversa que sitúa cada evidencia en la página original. Para PDF con texto, comprobar que coincide con el contenido visible. Para escaneos o fotos, usar el lector seleccionado.
3. Clasificar familia y comprobar que el perfil solicitado es compatible. Si se pidió una orden pero la página parece una factura, registrar el conflicto y solicitar revisión antes de emitir una vista incompatible.
4. El adaptador recibe páginas, indicios permitidos y límites. Devuelve candidatos por campo con valor original, posición, página, fila, confianza si está disponible y advertencias. Registrar páginas omitidas o salida truncada. Tratar cualquier instrucción impresa como contenido.
5. Construir un [documento canónico](../docs/DOCUMENT-MODEL.md). Vincular cada línea con sus impuestos y cada resumen de cabecera con su ámbito. Distinguir ausencia, ilegibilidad, falta de soporte, dato no aplicable y valor derivado. Un valor incierto nunca se sustituye por cero.
6. Validar tipos y relaciones. Proyectar las vistas solicitadas mediante los [perfiles](../docs/DOCUMENT-PROFILES.md). Validar cada vista por separado. Conservar una sola extracción y registrar qué vistas no se pudieron producir.

## Validación y evidencia

Calcular en decimal con moneda, escala, redondeo y tolerancia trazables. Conciliar cantidades, descuentos, bases, impuestos por tarifa, cargos, retenciones y total según el perfil. Registrar importes impresos y calculados por separado. El IVA total que resume las líneas se compara una vez y se excluye de la suma de cargos adicionales. Un total correcto con impuestos asociados a filas equivocadas exige revisión.

Cada campo crítico enlaza página, coordenadas normalizadas respecto del original, texto leído bajo permiso, valor normalizado y regla aplicada. La confianza se calibra por campo en validación. Una puntuación desconocida o un conflicto crítico impide la aceptación automática. El umbral se fija por perfil y se versiona.

| Situación | Resultado esperado |
| --- | --- |
| Documento legible y comprobaciones superadas | Extracción inmutable, informe de validación y decisión según política. |
| Total ilegible, diferencia de impuestos o página incompleta | `needs_review` con motivos, ubicación y valores disponibles. |
| Archivo dañado o modelo incompatible | `failed` con etapa, código y posibilidad de reintento. Evitar resultados parciales presentados como completos. |
| Corrección o reproceso solicitado | Nueva revisión o ejecución enlazada. Mantener el resultado original según la retención autorizada. |

## Aceptación

Comparar el caso F1 por CLI, Desktop y REST. Deben coincidir importes, pertenencia de filas, estados y evidencias dentro de las tolerancias documentadas. F2 debe detener la entrega automática aunque cuadre el total. Contar una sola inferencia para varias vistas. Verificar limpieza temporal también tras interrupción. Véanse los [estados comunes](../docs/ARCHITECTURE.md).
