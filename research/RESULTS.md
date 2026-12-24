# Registro público del benchmark de WarThoth

[Protocolo](README.md) · [Candidatos](MODELS.md) · [Norma de evidencia](../docs/BENCHMARK.md) · [Ficha por intento](../docs/BENCHMARK-RUN.md) · [Artículo](MANUSCRIPT.md)

**Hay tres versiones medidas con documentos de validación: v0.1, v0.2 y v0.3.** Todavía no hay resultados con la prueba reservada. Las pruebas con facturas reales son pequeñas, de 12 a 48 documentos, y no representan todos los formatos. Las fichas de los fabricantes y los ejemplos ficticios quedan fuera del registro de resultados.

## Ejecuciones

| ID y ficha | Fecha UTC | Tarea y versión del protocolo | Sistema y datos | Estado | Evidencia y réplica |
| --- | --- | --- | --- | --- | --- |
| [001](runs/001-v0.1.md) | 2026-12-22 | Extracción de facturas, protocolo en preparación | WarThoth v0.1 (GLM-OCR con LoRA), facturas ficticias | Terminada: cumple 3 de 4 criterios | [Resultado](runs/001-v0.1.md#resultado). Sin réplica |
| [002](runs/002-v0.2.md) | 2026-12-23 | Factura estándar v1.0 de varios países, 100 documentos de validación | WarThoth v0.2, datos públicos y ficticios | Terminada. JSON 98 %, F1 de campos 0,863 y de líneas 0,809 en ficticias; 9 de 48 aceptadas con error crítico | Cumple 3 de 6 criterios. Una página: 0,988. Varias páginas: 0,777. Emisor correcto en 20 de 24 facturas reales |
| [003](runs/003-teachers.md) | 2026-12-23 | Propuesta de campos sin anotar, protocolo en preparación | NuExtract3, Xiaomi-OCR-0 y PaddleOCR-VL-1.8, datos públicos y ficticios | Terminada: no cumple el criterio de acierto y no entra en la v0.3 | [Resultado](runs/003-teachers.md#segundo-ensayo-no-cumple). Coincidencia correcta en 338 de 356 campos (94,9 %, meta 98 %), con 58 documentos comparables de 96. Sin réplica |
| [004](runs/004-v0.3.md) | 2026-12-23 | Factura estándar v1.0 de varios países | WarThoth v0.3, 7.764 documentos de entrenamiento y 289 de validación | Terminada. JSON 99,7 %, F1 de campos 0,974 y de líneas 0,975 en ficticias compartidas con la v0.2 | [Resultado](runs/004-v0.3.md#resultado). Cumple 7 de 9 metas. Emisor correcto en 16 de 24 facturas reales nuevas; 8 de 163 aceptadas con error crítico. Sin réplica |

Cada intento publicable tendrá una fila y su propia ficha, incluidos fallos e interrupciones. Una repetición enlazará el intento anterior. Las correcciones se añadirán con referencia a la versión que corrigen. La información restringida permanece en el registro interno.

## Trazabilidad de afirmaciones

| Tabla o afirmación publicada | Métrica y conjunto de prueba | Ejecuciones | Procedimiento de cálculo | Estado de reproducción |
| --- | --- | --- | --- | --- |
| El ajuste mejora el F1 de campos de 0,055 a 0,917 | F1 de campos, 40 facturas ficticias de validación | [001](runs/001-v0.1.md#resultado) | Evaluador de `warthoth_lab`, tolerancia aritmética 1 | Una corrida, sin réplica |
| El ajuste mejora el F1 de líneas de 0 a 0,626 | F1 de líneas completas, las mismas 40 facturas | [001](runs/001-v0.1.md#resultado) | El mismo | Una corrida, sin réplica |
| 16 de 34 facturas aceptadas tenían un error crítico | Errores en aceptadas, las mismas 40 facturas | [001](runs/001-v0.1.md#resultado) | El mismo, con la regla de aceptación del 22 de diciembre | Una corrida, sin réplica |
| Emisor correcto en 1 de 12 facturas reales | Coincidencia con el XML, 12 facturas de una plantilla | [001](runs/001-v0.1.md#primera-prueba-con-facturas-reales) | Comparación en una máquina propia | Solo agregados: los documentos son privados |
| La v0.3 sube el F1 de campos de 0,863 a 0,974 y el de líneas de 0,809 a 0,975 | 80 facturas ficticias de validación, las mismas para v0.2 y v0.3 | [004](runs/004-v0.3.md#resultado) | Evaluador de `warthoth_lab`, tolerancia aritmética 1 | Una corrida, sin réplica |
| Cantidad correcta en 42 de 42 líneas y emisor en 16 de 24 facturas | Coincidencia con el XML, 24 facturas reales de una plantilla | [004](runs/004-v0.3.md#facturas-reales) | Comparación en una máquina propia | Solo agregados: los documentos son privados |

Una afirmación de rendimiento debe enlazar aquí su evidencia. Los resultados que solo se puedan divulgar como agregados se identificarán como tales y se describirá el límite de reproducibilidad.
