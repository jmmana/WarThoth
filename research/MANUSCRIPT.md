# WarThoth y la extracción de facturas en español con modelos compactos

**Borrador de investigación** · [Protocolo](README.md) · [Comparación prevista](MODELS.md) · [Revisión del artículo](https://github.com/jmmana/WarThoth/issues/20)

**Estado editorial.** Estudio en diseño. Faltan los experimentos, la revisión de resultados y la confirmación de autores. Sin envío editorial ni preprint.

## Resumen

Una factura puede cuadrar aritméticamente aun cuando se haya asociado un impuesto al producto equivocado. Proponemos estudiar si la supervisión de varios modelos ayuda a un extractor compacto a conservar esas relaciones al procesar facturas en español con diseños desconocidos. Compararemos la base sin ajuste, el ajuste con referencias verificadas y el ajuste que incorpora etiquetas propuestas por varios modelos y revisadas contra el documento. Mediremos la proporción de facturas procesadas automáticamente y la frecuencia de errores críticos en las aceptadas. La evaluación separará lectura de imágenes, extracción desde PDF con texto y procesamiento de datos estructurados. También mediremos el coste de inferencia local y la necesidad de revisión humana.

## Abstract

**WarThoth: Learning to extract Spanish-language invoices from multiple teachers under an automation risk constraint**

An invoice can balance even when a tax has been assigned to the wrong item. We propose to test whether supervision from multiple document models helps a compact extractor preserve these relationships on unfamiliar invoice layouts. We will compare an unchanged base model, supervised fine-tuning with verified labels, and fine-tuning augmented with reviewed teacher annotations. Our primary outcomes are automatic acceptance coverage and the share of accepted invoices containing critical errors. We will evaluate page images, native PDF text and structured inputs separately, report local inference costs and quantify the need for human review.

## 1. Motivación

Un sistema de cuentas por pagar consume importes, identificadores, renglones y relaciones entre ellos. El problema de investigación consiste en determinar qué errores sobreviven a los controles de esquema y conciliación. El análisis estudiará la transferencia a nuevos emisores y plantillas en facturas en español. Las conclusiones se limitarán a los dominios y equipos evaluados.

## 2. Trabajos relacionados e hipótesis

[DocILE](https://arxiv.org/abs/2302.05658) trata la extracción de campos y el reconocimiento de líneas como tareas diferenciadas. [GLM-OCR](https://arxiv.org/abs/2603.10910) aborda el análisis visual y la extracción solicitada por esquema en un modelo compacto. [Xiaomi-OCR-0](https://huggingface.co/xiaomi-research/Xiaomi-OCR-0) emplea varios expertos para proponer anotaciones durante la preparación de datos.

Nuestra hipótesis principal es que las etiquetas de varios docentes, verificadas contra evidencia independiente, aumentan la cobertura del alumno a igual límite de error. Una hipótesis alternativa es que los docentes comparten sesgos de lectura y aportan poco frente al ajuste supervisado con datos verificados. La comparación incluirá ambas posibilidades.

## 3. Método

La unidad de análisis será una factura completa con todas sus páginas. Antes de ajustar cualquier modelo se separarán los documentos relacionados y se reservarán emisores o formatos para evaluar generalización. Se distinguirán las fuentes reales y sintéticas, y se documentarán los criterios de exclusión. Un campo presente únicamente en un XML auxiliar quedará fuera de la evaluación visual.

Para cada sistema, el umbral de revisión se elegirá en validación. El estudio principal comparará el alumno ajustado con etiquetas verificadas frente al que aprende también de sugerencias revisadas. La comparación mantendrá la misma base y el mismo presupuesto. Se informará el efecto de retirar cada docente. El [protocolo](README.md) define las métricas, los controles contra filtraciones y el tratamiento de abstenciones.

## 4. Resultados previstos para el informe

Los experimentos siguen pendientes. Cada cifra remitirá al [registro de ejecuciones](RESULTS.md). El informe presentará tres tablas con denominadores y medidas de incertidumbre cuando proceda.

| Tabla | Comparación | Variables |
| --- | --- | --- |
| 1. Extracción | Sistemas individuales por modalidad | Campos críticos, F1 de filas, impuestos por ámbito, errores sin respaldo |
| 2. Aprendizaje | Base, ajuste supervisado, ajuste con docentes y retirada individual | Cobertura, errores aceptados y variación por emisor o plantilla |
| 3. Despliegue | Alumno local, segunda lectura selectiva y conjunto | Latencia p50 y p95, memoria máxima, páginas, fallos y revisión humana |

## 5. Discusión y disponibilidad

El análisis comprobará si la mejora se concentra en plantillas repetidas y si el ahorro en revisión compensa el cómputo adicional. Se estudiarán errores de asociación, importes con separadores locales, impuestos resumidos y líneas repartidas entre páginas. Se explicará por qué los datos de una jurisdicción y las pruebas sintéticas tienen alcance limitado.

El paquete reproducible indicará qué datos se pueden obtener, las revisiones de los modelos, el método de evaluación y las instrucciones para repetir la parte abierta. Los ejemplos de errores se recrearán con datos ficticios. Para fuentes restringidas se respetarán las condiciones de acceso y difusión de cada artefacto. No se prometerá acceso a documentos de terceros.

## 6. Registro editorial

| Hito | Evidencia pendiente |
| --- | --- |
| Cierre del protocolo | Revisión fijada, población, campos críticos y criterios de selección |
| Revisión científica y de privacidad | Tablas verificadas, limitaciones, permisos, autoría, contribuciones y declaraciones |
| Elección del destino | Alcance, costes, revisión por pares y política de preprints |
| Preprint, si procede | Enlace y versión del depósito público |
| Envío y publicación | Estado confirmado y fecha por etapa. Añadir referencia persistente cuando exista |

[Seguimiento de la publicación](https://github.com/jmmana/WarThoth/issues/21)
