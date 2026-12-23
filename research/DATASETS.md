# Fuentes de imágenes de facturas y recibos

**37 referencias internacionales** · Revisión del 22 de diciembre de 2026 · [Protocolo](README.md) · [Permisos](../docs/DATASET-GOVERNANCE.md) · [Seguimiento en #18](https://github.com/jmmana/WarThoth/issues/18) · [English summary](#english-summary)

Para evaluar una factura completa necesitamos saber qué campos anotó cada fuente. Una foto con el total correcto puede servir para comprobar la cabecera y dejar sin respuesta si el modelo asignó el IVA al producto correcto. Este catálogo distingue esas tareas y señala qué falta verificar en cada colección.

Para buscar por país, consulta el [índice de América](AMERICAS.md) y las [47 fuentes de América Latina](LATAM.md). Allí se separan las fotos de facturas manuscritas de Bolivia, los PDF de prueba de Colombia y las boletas simuladas de Chile, entre otros casos.

[Facturas y servicios](#facturas-y-servicios) · [Recibos con productos](#recibos-con-productos) · [Lectura y calidad visual](#lectura-y-calidad-visual)

[Capturas y mezclas](#capturas-reales-y-colecciones-mixtas) · [OCR y segmentación](#escaneos-ocr-y-segmentación) · [Datos sintéticos](#facturas-generadas-y-extracción-estructurada) · [Pruebas](#cómo-elegir-una-prueba) · [Control de duplicados](#control-de-duplicados)

## Por dónde empezar

| Pregunta de evaluación | Primera fuente que conviene revisar | Límite de la referencia |
| --- | --- | --- |
| ¿Distingue el emisor del comprador y reconoce el número de factura? | InvoicesReceiptsPT | Anota identificación fiscal e IVA del documento. Faltan los productos. |
| ¿Asocia cantidad, precio e importe con la misma fila? | SCU-CENG y CORD v2 | Comprobar los campos vacíos y los descuentos antes de calcular diferencias. |
| ¿Distingue la tasa de una línea del impuesto total? | SCU-CENG e IngCrowd | Verificar la relación entre línea e impuesto. Una tasa visible o un impuesto agregado no bastan para validar el importe fiscal de cada producto. |
| ¿Cuánto cambia la lectura al doblar el papel o variar la luz? | Inv3DReal y ExpressExpense SRD | Mantener juntas las tomas del mismo documento y registrar la legibilidad por campo. |

**Cobertura pendiente.** El [estudio inicial](README.md) requiere facturas en español de emisores y plantillas desconocidos. Sigue pendiente conseguir fotos colombianas con NIT, numeración, líneas, impuestos y totales revisados por personas. También se necesitan fotos sin XML. Las órdenes de compra requieren su propio inventario.

## Facturas y servicios

Las cantidades corresponden a la edición enlazada. Una fila, una foto y una operación comercial pueden representar unidades distintas. La última columna resume lo que declara cada fuente. Cada uso de estas fuentes en WarThoth queda pendiente de revisión.

| N.º y fuente | Volumen y captura | Datos disponibles y límites | Licencia o condición declarada |
| --- | --- | --- | --- |
| 01 · [InvoicesReceiptsPT](https://huggingface.co/datasets/Francisco-Cruz/InvoicesReceiptsPT) | Portugal · 1.003 imágenes de facturas y recibos. Sin desglose por dispositivo. | JSON con empresa, dirección, NIF de ambas partes, número, fecha, IVA y total. Los registros de Zenodo enlazados forman parte de esta colección. | [Apache-2.0 en la ficha](https://huggingface.co/datasets/Francisco-Cruz/InvoicesReceiptsPT/tree/main). |
| 02 · [Invoice Checkmark Annotations](https://huggingface.co/datasets/AlroWilde/invoice-checkmark-annotations) | Unas 600 fotos y escaneos en ucraniano, chino y sueco. | JSON con texto y campos marcados a mano, incluidos comprador, impuestos e importes de línea. Evaluar aparte el efecto de las marcas. | Apache-2.0 según el autor. |
| 03 · [VATID](https://github.com/FuxiJia/InvoiceDatasets) | China · 100 fotos de facturas de IVA, repartidas 50/50. | Palabras y caracteres localizados en la página. Permite buscar encabezados de columnas. | Licencia pendiente de confirmar. |
| 04 · [TID](https://github.com/FuxiJia/InvoiceDatasets) | China · 228 fotos de facturas de taxi, repartidas 114/114. | Localización de palabras y caracteres en documentos de 25 provincias. | Licencia pendiente de confirmar. |
| 05 · [Inv3DReal](https://felixhertlein.github.io/inv3d/) | 360 fotos de celular de facturas impresas y deformadas para la prueba. | Perspectiva, arrugas, pliegues y sombras. Elegir las dos partes de **Inv3DReal**. La colección **Inv3D** contiene imágenes renderizadas. | Confirmar las condiciones de la parte fotográfica. |
| 06 · [Brazilian Bills and Invoices](https://huggingface.co/datasets/HumynLabs/Brazilian_Bills_and_Invoices_Dataset) | Brasil · 8 filas en el visor. Fotos, escaneos y posibles fuentes simuladas. | Cuentas de servicios en portugués. Falta confirmar la procedencia de cada imagen y si dispone de valores de referencia. | CC BY 4.0. Revisar también las limitaciones indicadas por el autor. |

## Recibos con productos

| N.º y fuente | Volumen y captura | Datos disponibles y límites | Licencia o condición declarada |
| --- | --- | --- | --- |
| 07 · [SCU-CENG Receipt Field](https://github.com/SCU-CENG/Receipt-Dataset) | Turquía · 1.068 fotos de celular. | JSON con comercio, fecha, hora, identificador, artículos, tasas, impuestos y total. Una cantidad o un precio vacío no equivale a cero. | MIT en el repositorio. |
| 08 · [CORD v2](https://huggingface.co/datasets/naver-clova-ix/cord-v2) | Indonesia · 1.000 imágenes públicas de recibos de papel. | `gt_parse` agrupa cantidades, precios, descuentos, impuestos y totales. La [edición pública](https://github.com/clovaai/cord) omite campos del comercio. | CC BY 4.0. |
| 09 · [DEK Receipt CORD](https://huggingface.co/datasets/SvetaLana25/dek-receipt-cord-parquet) | Ruso en los ejemplos · 99 filas en Parquet. Fotos de celular preprocesadas. | JSON con comercio, fecha, artículos, precios y totales. La descripción menciona 100 ejemplos. | Licencia pendiente de confirmar. |
| 10 · [Receipts OCR de docjay131](https://huggingface.co/datasets/docjay131/receipts-ocr-dataset) | Inglés en los ejemplos · 230 fotos JPEG. | JSON con productos, precios, cantidades, impuestos, propina y total. Gemini generó las etiquetas. La prueba requiere una revisión humana independiente. | MIT según la ficha. |
| 11 · [IngCrowd Japanese Receipts](https://huggingface.co/datasets/IngCrowd/japanese-receipts-detailed) | Japón · 1.010 fotos de celular en la [edición básica](https://huggingface.co/datasets/IngCrowd/japanese-receipts-basic). | 100 de las mismas fotos tienen regiones y transcripciones de comercio, líneas, base imponible, impuestos y pago. Usar las imágenes de la edición detallada con sus propias cajas. | CC BY-NC 4.0. Uso no comercial. |
| 12 · [KORIE](https://github.com/MahmoudSalah/KORIE) | Corea del Sur · 774 recibos según GitHub. Fotos y escaneos. | OCR, códigos, cantidades, precios, subtotal e impuestos. El [artículo](https://www.mdpi.com/2227-7390/14/1/187) describe 748 escaneos y un subconjunto móvil en crecimiento. | CC BY 4.0 para los datos. |
| 13 · [ReceiptSense / CORU](https://huggingface.co/datasets/abdoelsayed/CORU) | Árabe e inglés · 20.000 recibos para detección, obtenidos mediante DISCO. | Comercio, fechas, productos y precios. Las 10.000 anotaciones de artículos corresponden a [otra tarea](https://github.com/Update-For-Integrated-Business-AI/CORU) y no se suman al recuento de documentos. | La ficha declara CC BY 4.0 en el encabezado y MIT en el texto. Aclarar con los autores. |
| 14 · [WildReceipts OCR Train](https://huggingface.co/datasets/mychen76/wildreceipts_ocr_train) | Principalmente inglés · 1.265 registros con fotos de varias fuentes. | OCR, cajas, etiquetas, JSON y XML. Revisar los errores de reconocimiento y el solapamiento con WildReceipt. | Revisar las condiciones de cada subconjunto. |

## Lectura y calidad visual

| N.º y fuente | Volumen y captura | Datos disponibles y límites | Licencia o condición declarada |
| --- | --- | --- | --- |
| 15 · [UIT-MLReceipts](https://www.rev-jec.org/index.php/rev-jec/article/view/330) | Vietnamita e inglés · 2.147 imágenes de celulares y redes sociales. | Cajas y texto de comercio, dirección, fecha, hora y total. El [artículo](https://mail.rev-jec.org/index.php/rev-jec/article/download/330/310) indica cómo solicitar o consultar los datos. Falta confirmar la descarga. | Investigación no comercial. |
| 16 · [ReceiptVQA](https://github.com/phong-lt/LiGT_VQA) | Vietnam · 9.500 imágenes de recibos fotografiados. | [64.812 preguntas y respuestas manuales](https://arxiv.org/html/2502.19202v1). Incluye imágenes de MC-OCR. Controlar el solapamiento antes de combinar fuentes. | CC BY-NC-SA 4.0. El repositorio indica uso de investigación. |
| 17 · [ReceiptQA](https://huggingface.co/datasets/mahmoud2019/ReceiptQA) | 3.500 fotos de celular según el [artículo](https://www.mdpi.com/2227-7390/13/11/1760). El visor muestra 3.526 filas. | Preguntas de personas y de un modelo. Comprobar posibles coincidencias con CORU por el origen común en DISCO. | MIT según la ficha. |
| 18 · [ExpressExpense SRD anotado](https://zenodo.org/records/13688441) | 200 fotos de recibos de restaurantes. | OCR y cuatro esquinas del papel. La [versión original](https://expressexpense.com/blog/free-receipt-images-ocr-machine-learning-dataset/) contiene las mismas imágenes. | MIT para el original. Confirmar los términos de las anotaciones por separado. |
| 19 · [Open Prices](https://huggingface.co/datasets/openfoodfacts/open-prices) | Internacional · cantidad variable de comprobantes. | Filtrar `proof_type` por `RECEIPT` y agrupar por `proof_file_path`. Una foto puede respaldar varios precios. Para Colombia, buscar COP y confirmar la ubicación del comercio. | ODbL para la base y CC BY-SA 4.0 para las imágenes. |
| 20 · [UniqueData Grocery Receipts](https://huggingface.co/datasets/UniqueData/ocr-receipts-text-detection) | Inglés según la ficha · [muestra de 54,6 MB](https://huggingface.co/datasets/UniqueData/ocr-receipts-text-detection/tree/main/data). | Fotos de supermercado y XML con cajas y texto de comercio, artículos, fecha, hora y total. | Muestra CC BY-NC-ND 4.0. Colección completa de pago. |

## Capturas reales y colecciones mixtas

| N.º y fuente | Volumen y captura | Datos disponibles y límites | Licencia o condición declarada |
| --- | --- | --- | --- |
| 21 · [WildReceipt](https://github.com/open-mmlab/mmocr/blob/main/configs/kie/sdmgr/README.md) | Inglés · 1.740 imágenes según el desglose experimental de los [autores](https://arxiv.org/pdf/2103.14470). | 25 clases y 68.975 cajas de texto. Se usan 1.268 imágenes para entrenar y 472 para probar. Contrastar con la edición 14. [Ikomia](https://github.com/Ikomia-hub/dataset_wildreceipt) ofrece un conversor. | [MMOCR](https://mmocr.readthedocs.io/en/dev-1.x/user_guides/data_prepare/datasetzoo.html#wildreceipt) no especifica licencia para los datos. |
| 22 · [ReceiptBench](https://huggingface.co/datasets/T0rl/ReceiptBench) | [10.656 imágenes](https://arxiv.org/abs/2605.22413) de compras, viajes, hoteles y otros comprobantes. | 19 campos. Distingue lectura literal, normalización, inferencia y estructura de tablas. [Protocolo y código](https://github.com/wwwT0ri/ReceiptBench). | MIT en la ficha. Revisar la procedencia de las imágenes. |
| 23 · [MC-OCR](https://www.rivf2021-mc-ocr.vietnlp.com/dataset) | Vietnam · más de 2.000 fotos de celular. | Calidad de imagen, vendedor, dirección, fecha y total. Agrupar con los documentos reutilizados en ReceiptVQA (16). | Investigación con registro y acuerdo de uso. |
| 24 · Invoices and Receipts OCR [v1](https://huggingface.co/datasets/mychen76/invoices-and-receipts_ocr_v1) y [v2](https://huggingface.co/datasets/mychen76/invoices-and-receipts_ocr_v2) | 2.238 y 3.238 filas, respectivamente. Origen y captura por verificar. | Imágenes, OCR y datos estructurados. Revisar serialización y duplicados entre ediciones. No se confirmó la atribución a Expensify. | Verificar cada fuente original. |
| 25 · [Korean Receipts](https://huggingface.co/datasets/HumynLabs/Korean_Receipts_Dataset) | Corea del Sur · 20 fotos y escaneos en el visor. | Muestra de comercios y restaurantes para estudiar caracteres y maquetación. Comprobar si hay transcripciones antes de medir OCR. | CC BY 4.0 según la ficha. |
| 26 · [AraReceipt](https://huggingface.co/datasets/IslamMesabah/AraReceipt) | 100 imágenes con texto árabe y escritura mixta procedentes de ReceiptSense (13). | 4.609 regiones revisadas, 25 clases y categoría de exclusión. Útil para comprobar el orden de lectura. | La ficha indica MIT. Aclarar también la discrepancia de la fuente 13. |
| 27 · [Goodspot EU/NA Receipts](https://huggingface.co/datasets/Goodspotai/goodspot-eu-na-receipts) | Europa y Norteamérica · 319 filas visibles. **Solo etiquetas.** | El autor describe 320 comprobantes. Las rutas remiten a archivos externos. Se necesita acceso independiente a las imágenes para una prueba visual. | CC BY 4.0 para la ficha de etiquetas. |

## Escaneos, OCR y segmentación

| N.º y fuente | Volumen y captura | Datos disponibles y límites | Licencia o condición declarada |
| --- | --- | --- | --- |
| 28 · [SROIE 2019](https://huggingface.co/datasets/jsdnrs/ICDAR2019-SROIE) | 987 recibos escaneados en la edición corregida. | Texto, cajas, empresa, fecha, dirección y total. [Darentang](https://huggingface.co/datasets/darentang/sroie) ofrece otra vía al mismo benchmark. | CC BY 4.0 en la edición enlazada. |
| 29 · [Nanonets Key Information Extraction](https://huggingface.co/datasets/nanonets/key_information_extraction) | 987 filas con imagen y campos. Captura sin confirmar. | Proveedor, dirección, identificadores, fecha e importes. Comprobar solapamiento con SROIE antes de combinar. | Apache-2.0 en la ficha. |
| 30 · [Invoices Google OCR](https://huggingface.co/datasets/amaye15/invoices-google-ocr) | 16.829 registros con imagen. Modalidad sin confirmar. | Texto y coordenadas de OCR. Verificar granularidad y exactitud contra el original. La ficha no confirma la atribución a AMEX. | Licencia pendiente de confirmar. |
| 31 · [Invoice Extraction Benchmark](https://huggingface.co/datasets/drew-ipp/invoice-extraction-benchmark) | **181 documentos sintéticos** en PDF, JPEG y PNG. | Casos difíciles, respuestas JSON y [evaluador](https://github.com/DrewKraken/invoice-extraction-benchmark). Reservar para regresión y evaluar aparte de las fotos reales. | CC BY 4.0 en la ficha. |
| 32 · [ReceiptExtractorIS](https://universe.roboflow.com/ilai-k-pp5lo/receiptextractoris) | 4.312 imágenes en Roboflow Universe. | Segmentación de instancias para localizar y recortar el papel. Permite evaluar el contorno antes del OCR. | CC BY 4.0 en la ficha. |

## Facturas generadas y extracción estructurada

| N.º y fuente | Volumen y captura | Datos disponibles y límites | Licencia o condición declarada |
| --- | --- | --- | --- |
| 33 · [FATURA](https://zenodo.org/records/10371464) | 10.000 facturas generadas con 50 plantillas. Hay variantes de fondo. | 24 clases, cajas y texto en JSON, COCO y formato para Transformers. Mantener juntas las variantes. [FATURA2 en Hugging Face](https://huggingface.co/datasets/mathieu1256/FATURA2-invoices). | CC BY 4.0 en la edición de Hugging Face. |
| 34 · [High-Quality Invoice Images for OCR](https://huggingface.co/datasets/Voxel51/high-quality-invoice-images-for-ocr) | 8.181 imágenes de alta resolución. | 1.489 con anotación JSON y OCR, 6.692 sin anotación. La ficha describe indicios de generación sintética. | Confirmar la licencia de la [fuente de Kaggle](https://www.kaggle.com/datasets/osamahosamabdellatif/high-quality-invoice-images-for-ocr). |
| 35 · [Invoices Donut Data v1](https://huggingface.co/datasets/katanaml-org/invoices-donut-data-v1) | 501 filas en el visor. La ficha describe 500 documentos. | Imagen y estructura `gt_parse` para extracción directa. Procede de [facturas generadas](https://data.mendeley.com/datasets/tnj49gpmtz/2). | MIT en la ficha de la adaptación. Revisar los términos originales. |
| 36 · [Invoice OCR JSON](https://huggingface.co/datasets/GokulRajaR/invoice-ocr-json) | 5.189 filas. Facturas sintéticas o anonimizadas según el editor. | GPT-4o generó las salidas. Comparte la fuente de Kaggle con la entrada 34. Revisar etiquetas y normalizar los distintos esquemas. | La ficha remite a la licencia de origen. Confirmarla antes del uso. |
| 37 · [Synthetic Receipts OCR](https://huggingface.co/datasets/albertobarnabo/synthetic-receipts-ocr) | 32.000 registros generados en cinco configuraciones regionales. | Cada recibo tiene una versión limpia y otra degradada, transcripción, cajas de palabras y campos. Comparar las dos versiones dentro de la misma partición. | Apache-2.0 en la ficha. |

## Cómo elegir una prueba

| Etapa | Selección propuesta | Comprobación |
| --- | --- | --- |
| Recorte de la foto | ReceiptExtractorIS para la máscara y WildReceipt para las regiones de texto | Medir la intersección sobre unión de la máscara cuando exista referencia. Revisar si el recorte elimina el primer renglón, el total o los impuestos. |
| De la imagen al JSON | CORD v2, Invoices and Receipts OCR v2 y FATURA | Comparar Qwen-VL, InternVL o Donut solo cuando las referencias admitan el mismo campo. Medir por separado cabecera, asociación de ítems y totales. Una caja de texto por sí sola no determina a qué fila pertenece el valor. |
| Casos difíciles | Invoice Extraction Benchmark y ReceiptBench | Publicar por separado los errores de regresión sintética y los de lectura de documentos reales. Mantener las respuestas de evaluación fuera del entrenamiento. |

## Control de duplicados

El inventario público de tres colecciones permite comparar los identificadores de los archivos de imagen de Git. Para reproducir el conteo, abrir las revisiones indicadas, contar las imágenes en las carpetas de datos y agrupar por identificador de contenido. Excluir miniaturas y ejemplos de la portada.

| Revisión pública | Archivos de imagen | Contenidos distintos |
| --- | ---: | ---: |
| [SCU-CENG](https://github.com/SCU-CENG/Receipt-Dataset/tree/f88a3cbf8c04be5e86460b7f19c5e11fa14df305) · imágenes originales | 1.068 | 1.062 |
| [VATID](https://github.com/FuxiJia/InvoiceDatasets/tree/e0c2ab03a253552133f1a771b9a77eb20db20865/dataset/images) · ambas particiones de IVA | 100 | 100 |
| [TID](https://github.com/FuxiJia/InvoiceDatasets/tree/e0c2ab03a253552133f1a771b9a77eb20db20865/dataset/images) · ambas particiones de taxi | 228 | 228 |
| **Tres colecciones** | **1.396** | **1.390** |

Los seis pares idénticos se concentran en SCU-CENG. Dos capturas distintas de una misma factura pueden tener identificadores diferentes. Antes de separar entrenamiento, validación y prueba, agrupar también fotos, recortes, reimpresiones, PDF y XML de la misma operación. Después aplicar la [separación por emisor y plantilla](README.md).

## Antes de usar una fuente

1. **Fijar la edición.** Completar la [ficha del dataset](../docs/DATASET-CARD.md) con procedencia, revisión, idioma, familia documental, modalidad de captura y método de anotación.
2. **Revisar los permisos por operación.** Registrar por separado entrenamiento, evaluación, procesamiento externo, publicación de estadísticas, redistribución de ejemplos, uso de predicciones docentes y distribución de pesos o adaptadores. Aplicar la [política de datos](../docs/DATASET-GOVERNANCE.md). Si falta permiso para una operación, excluir esa fuente de la operación.
3. **Comprobar la referencia.** Separar los campos visibles de los calculados, distinguir impuestos de cabecera y de línea y revisar con personas los campos de prueba. Registrar errores, exclusiones y condiciones de captura según el [protocolo de evaluación](../docs/BENCHMARK.md).
4. **Conservar la evidencia en el entorno autorizado.** Este directorio contiene referencias públicas. La incorporación a [Kaggle](../kaggle/README.md) requiere autorización para ese entorno. Las aprobaciones e inventarios privados se conservan por separado.

## English summary

This catalog lists 37 references, including alternate editions and labels, for invoice and receipt research. Start with InvoicesReceiptsPT for invoice headers, SCU-CENG and CORD v2 for line items, and Inv3DReal for camera distortion. The study still needs independently annotated Spanish invoices from unseen issuers and layouts. Each proposed use requires a separate [permissions review](../docs/DATASET-GOVERNANCE.md). The table counts describe the source collections. WarThoth model evaluations belong in the [results register](RESULTS.md).
