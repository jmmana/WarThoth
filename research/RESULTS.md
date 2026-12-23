# Registro público del benchmark de WarThoth

[Protocolo](README.md) · [Candidatos](MODELS.md) · [Norma de evidencia](../docs/BENCHMARK.md) · [Ficha por intento](../docs/BENCHMARK-RUN.md) · [Artículo](MANUSCRIPT.md)

**Solo hay una medición propia, con facturas ficticias de validación.** Todavía no hay resultados con la prueba reservada, y la primera prueba con facturas reales es de solo 12, de una misma plantilla. Las fichas de los fabricantes y los ejemplos ficticios quedan fuera del registro de resultados.

## Ejecuciones

| ID y ficha | Fecha UTC | Tarea y versión del protocolo | Sistema y datos | Estado | Evidencia y réplica |
| --- | --- | --- | --- | --- | --- |
| [001](runs/001-v0.1.md) | 2026-12-22 | Extracción de facturas, protocolo en preparación | WarThoth v0.1 (GLM-OCR con LoRA), facturas ficticias | Terminada: cumple 3 de 4 criterios | [Resultado](runs/001-v0.1.md#resultado). Sin réplica |
| [002](runs/002-v0.2.md) | Pendiente | Factura estándar v1.0 de varios países, protocolo en preparación | WarThoth v0.2, datos públicos y ficticios | Datos listos, sin entrenar | Sin resultado |

Cada intento publicable tendrá una fila y su propia ficha, incluidos fallos e interrupciones. Una repetición enlazará el intento anterior. Las correcciones se añadirán con referencia a la versión que corrigen. La información restringida permanece en el registro interno.

## Trazabilidad de afirmaciones

| Tabla o afirmación publicada | Métrica y conjunto de prueba | Ejecuciones | Procedimiento de cálculo | Estado de reproducción |
| --- | --- | --- | --- | --- |

Una afirmación de rendimiento debe enlazar aquí su evidencia. Los resultados que solo se puedan divulgar como agregados se identificarán como tales y se describirá el límite de reproducibilidad.
