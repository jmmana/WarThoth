# Ficha de ejecución del benchmark

Usar una ficha por intento bajo el [estándar de evidencia](BENCHMARK.md). Los datos restringidos permanecen en su entorno autorizado. En la versión pública incluir solo referencias y contenido aptos para difusión. Si algo no aplica, explicar por qué.

## Identificación y objetivo

| Campo | Valor a registrar |
| --- | --- |
| Ejecución | ID único, fecha y hora UTC, responsable, tarea y ejecución anterior si aplica |
| Propósito | Hipótesis, referencia de comparación, pregunta y criterio de éxito fijado previamente |
| Tipo y estado | Piloto, validación, prueba final o réplica. Planificada, completa, parcial, fallida o cancelada |
| Variante | Nombre propuesto o verificado, parámetros reales, versión de los pesos, configuración de referencia y beneficio mínimo esperado |
| Versiones | Commit, protocolo, esquema, perfil, evaluador y reglas de normalización |
| Divulgación | Abierta, agregados autorizados o interna. Responsable de la revisión y alcance permitido |

## Datos y procedimiento

- Fuente y versión, derechos por uso, unidad de análisis, muestreo, familias, país, idioma, modalidad y criterios de inclusión.
- Para facturas, sentido de la operación (emitida o recibida), copias coincidentes y estado del XML (verificado, ausente o dudoso). Confirmar que la entrada visual excluye el XML.
- Para [pruebas de calidad visual](BENCHMARK.md#fotos-reales-y-documentos-deteriorados), distinguir foto real, escaneo, página renderizada y variante simulada. Registrar defectos, intensidad, legibilidad, relación con el original y, si procede, transformación y semilla.
- Partición y comprobación de duplicados y solapamientos. Construcción, revisión e independencia de las etiquetas.
- Base y revisión, docentes, adaptador, OCR, extractor posterior, instrucciones, resolución, cuantización, límites de salida y umbrales.
- Entorno, bibliotecas, CPU, GPU, RAM, VRAM, semilla, lote, precisión, épocas, tiempo máximo, número de repeticiones y pasos exactos para repetir.
- Para un cambio de entrenamiento, especificar parámetros totales y ajustables, ejemplos, procedencia de etiquetas, objetivo, criterio de parada y punto de control seleccionado.

## Evidencia por caso

| ID de caso | Condición y campo | Referencia esperada | Resultado observado | Regla y tolerancia | Decisión y causa | Evidencia |
| --- | --- | --- | --- | --- | --- | --- |
| Por completar | | | | | | |

Para lotes grandes, enlazar el registro detallado del entorno correspondiente. Conservar salida original y normalizada. Un fallo antes de inferencia debe registrar etapa, causa, alcance y recuperación.

## Resultados

| Medida | Numerador y denominador o unidad | Referencia | Candidato | Diferencia e incertidumbre |
| --- | --- | --- | --- | --- |
| Elegibles, excluidos y causas | | | | |
| Aceptados, revisión, abstenciones y fallos | | | | |
| Cobertura y riesgo crítico | | | | |
| Campos, filas, tributos y conciliación | | | | |
| JSON, esquema y evidencia | | | | |
| Tiempo, RAM, VRAM y consumo de GPU | | | | |

Desglosar por país, idioma, familia, modalidad, calidad y disponibilidad de XML de referencia. Incluir documentos únicos, cobertura, riesgo crítico y grupos sin evidencia. Para variantes simuladas, registrar el cambio respecto al original. Justificar las métricas sin aplicar. Comprobar que coincidan los totales de casos. Describir errores frecuentes, regresiones, amenazas a la validez y decisión tomada.

## Reproducción y trazabilidad

Vincular configuración, artefactos permitidos, tablas del artículo, ID de la réplica, tolerancias y discrepancias. Registrar si la evidencia permite confirmar la conclusión, si es insuficiente o si contradice la hipótesis. Distinguir una ejecución terminada de una reproducida.
