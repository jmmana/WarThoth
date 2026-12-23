# Fotos y escaneos reales de facturas y recibos

**23 de diciembre de 2026** · [Investigación](README.md) · [Catálogo internacional](DATASETS.md) · [América Latina](LATAM.md) · [Permisos](../docs/DATASET-GOVERNANCE.md) · [English summary](#english-summary)

[Español](#facturas-y-comprobantes-en-español) · [Português](#fuentes-en-portugués) · [English](#inglés-y-fuentes-internacionales) · [Criterios de selección](#criterios-de-selección)

Para estudiar **facturas manuscritas**, las [199 fotos de Bolivia](https://github.com/Adalid-choque/invoice-extraction-demo/tree/4168c5bf7fd1fa3bcf9ae02b926a2532a6c198fe/data/images) permiten comparar tomas normales, con sombra e inclinadas. Para **productos y precios**, las [fotos brasileñas de ConsumIA](https://github.com/amsbr-tcc/consumia/tree/564cb00198bd84c8d5cca968b4263faf0812b63c/dados/fotos) tienen referencias en JSON. Para **NIF, IVA y totales**, Portugal ofrece un lote de empresa con descargas separadas de [813 imágenes](https://zenodo.org/records/6371710/files/1_Images.zip?download=1) y [sus anotaciones](https://zenodo.org/records/6371710/files/2_Annotations_Json.zip?download=1).

Las tablas enlazan las fuentes originales y distinguen el tamaño publicado de la selección revisada. Este catálogo solo contiene referencias a terceros. Antes de entrenar, verificar los permisos sobre imágenes y etiquetas, la presencia de datos personales y las condiciones para distribuir pesos o usar servicios de terceros. El seguimiento continúa en [#18](https://github.com/jmmana/WarThoth/issues/18).

## Facturas y comprobantes en español

La selección en español suma **237 archivos** en las fuentes siguientes. Una misma compra puede aparecer en varias tomas. Los enlaces de GitHub apuntan a revisiones concretas y la revisión visual de los lotes grandes se hizo por muestreo.

| Clave y fuente | Selección | Evidencia y utilidad |
| --- | ---: | --- |
| BO1 · [Cochabamba](https://github.com/Adalid-choque/invoice-extraction-demo/tree/4168c5bf7fd1fa3bcf9ae02b926a2532a6c198fe/data/images) | **199** | [CSV](https://github.com/Adalid-choque/invoice-extraction-demo/blob/4168c5bf7fd1fa3bcf9ae02b926a2532a6c198fe/data/annotations.csv) de facturas manuscritas con 176 números distintos. Hay 113 tomas normales, 43 con sombra y 43 inclinadas. Número, NIT, fecha, razón social y total de referencia. El autor usó SIAT. Verificar contra el papel. |
| BO2 · [Concilia](https://github.com/kendalXR/concilia/tree/46c0650b1fe1570a2cf852468c9edc0d89a6d95c/data/receipts) | **4** | Solo R028–R031. Facturas impresas de un emisor de Santa Cruz, fotografiadas de lado con un celular. [Anotaciones](https://github.com/kendalXR/concilia/blob/46c0650b1fe1570a2cf852468c9edc0d89a6d95c/eval/annotations_raw.json). El resto pertenece a SROIE. |
| PE1 · [Digitalizador de boletas](https://github.com/mort1zr/Boletas_Digitalizador/tree/8d1ade3bfdb08350bb638d68faf1065d4b9679f3/experimentos/datos/imagenes) | **8** | De 38 documentos del estudio hay 11 fotos públicas anonimizadas. Se separaron tres comprobantes de pago sin detalle de compra. [CSV manual](https://github.com/mort1zr/Boletas_Digitalizador/blob/8d1ade3bfdb08350bb638d68faf1065d4b9679f3/experimentos/datos/referencia.csv) con comercio, fecha y total. Fecha inferida en R10. |
| PE2 · [PDS2](https://github.com/PDS2-Project/Extraccion-de-Informacion-de-recibos-y-facturas/tree/a636e798afd628f004182fbf7cacc8d3419c1a27/Datasheet) | **11** | Diez tomas de boletas y una cuenta de electricidad. Hay papel arrugado, manos y fondos distintos. Se omitieron una imagen de aspecto digital y un archivo grande que no se logró revisar. Agrupar las tomas del mismo ticket. |
| PE3 · [Codi](https://github.com/ander0code/codi-be/tree/dc7d91b0ddbefbe1beef8ff1914d6e8f8ca4a09a) | **2** | Supermercado, con una imagen muy desenfocada. Útil para decidir cuándo pedir una nueva foto. |
| PE4 y CL2 · [ParserBoletas](https://github.com/rparraguezs/ParserBoletas/tree/362b5e241ffcbd01505472499334400b2a6ec8ed/boletas) | **8** | Siete fotos de gastos en Perú y una de transporte en Chile. Varias incluyen el comprobante comercial y el voucher juntos. Evitar sumar dos veces el mismo gasto. |
| CL1 · [OCR de boletas](https://github.com/chechoreyes/ocr-boletas/tree/da6f7f24a97905defc7a4908ec3a6becb46a7033/boletas) | **2** | Papel fotografiado en mano. Probar recorte e inclinación. |
| MX1 · [Tickets mexicanos](https://github.com/PabloIAIN/instrumento-ocr-tickets-mx/tree/a1275c10b19791b4943bdd64eb3d78af1478e4c1/imagenes) | **3** | El autor publica tres fotos y [36 anotaciones](https://github.com/PabloIAIN/instrumento-ocr-tickets-mx/tree/a1275c10b19791b4943bdd64eb3d78af1478e4c1/anotaciones). Solo tres anotaciones tienen una foto pública asociada. Texto por líneas y estructura JSON. |

**Particiones de BO1.** El cruce por nombre encontró las 199 correspondencias. La partición original incluye 134 fotos de 119 números para entrenamiento, 33 de 28 para validación y 32 de 29 para prueba. Ningún número aparece en dos particiones. El lote procede de una sola oficina. Hace falta comprobar la independencia de emisores y plantillas para evaluar generalización.

## Fuentes en portugués

En Brasil se seleccionaron **27 imágenes**. La colección de Portugal se contabiliza por separado. Los dos registros de Zenodo corresponden a los mismos documentos de la edición conjunta.

| Clave y fuente | Imágenes | Evidencia y utilidad |
| --- | ---: | --- |
| BR1 · [ConsumIA](https://github.com/amsbr-tcc/consumia/tree/564cb00198bd84c8d5cca968b4263faf0812b63c/dados/fotos) | **17** | Las autoras documentan 15 legibles y dos difíciles, una tapada y otra movida. [JSON](https://github.com/amsbr-tcc/consumia/blob/564cb00198bd84c8d5cca968b4263faf0812b63c/dados/casos_foto.json) con comercio, fecha, productos y total. Datos personales cubiertos según las autoras. Confirmar autorización. |
| BR2 · [Cupones NFC-e](https://github.com/lyndontavares/poc-fastapi-llm-ocr/tree/2a48228e804d4e01ec4d7c5ed0b54d4907586357/notas-fiscais) | **8** | Selección de nota1 a nota8. Combustible, comida y supermercado, con reflejos y variaciones de ángulo. Comprobar posibles vistas de una misma compra. |
| BR3 · [DANFE](https://github.com/RenataVerasVenturim/Extrair_dados_notas_fiscais/tree/fc172f4f6ed5d63a02e6d314d39dea0cc0c52f8b/Notas) | **2** | Formularios fiscales en papel con tabla, códigos y firma. Revisar información personal. |
| [InvoicesReceiptsPT](https://huggingface.co/datasets/Francisco-Cruz/InvoicesReceiptsPT) · [archivos](https://huggingface.co/datasets/Francisco-Cruz/InvoicesReceiptsPT/tree/main) | **1.003** en total | [813 de empresa](https://zenodo.org/records/6371710) y [190 personales](https://zenodo.org/records/7213544). [ZIP de 813 imágenes](https://zenodo.org/records/6371710/files/1_Images.zip?download=1) y [ZIP de anotaciones](https://zenodo.org/records/6371710/files/2_Annotations_Json.zip?download=1). Cabecera, NIF, IVA y total. Sin desglose por cámara ni etiquetas de productos. La ficha de Hugging Face declara Apache-2.0 y el lote de 813 en Zenodo declara CC BY 4.0. Conservar la licencia de la edición utilizada. |

## Inglés y fuentes internacionales

Las tres primeras filas reúnen **38 ejemplos**. Las demás describen el volumen de cada fuente. Hay colecciones con documentos en varios idiomas, páginas de origen incierto o acceso comercial. Conviene confirmar el idioma y el tipo de captura antes de incorporarlas.

| Clave y fuente | Volumen | Uso y límites |
| --- | ---: | --- |
| US1 · [Multimodal Receipt Processing](https://github.com/lordadrianbold/multimodal-receipt-processing/tree/2a0666458025e5f4e9768e984e896b7ea7b0a26f/test_receipts) | **6** | Fotos de comercios de EE. UU. Se excluyeron dos variantes sin QR. Agrupar vistas de Publix antes de repartir. |
| EN1 · [Receipt Photo](https://github.com/daniel-oliaraujo/visao-computacional-scanner-documentos/tree/e799e45b1ddf20b8f8d4b04c3a4223cfceeac09e/dataset/raw) · [Kaggle](https://www.kaggle.com/datasets/rajan3208/receipt-photo-for-extraction-text) | **19** | Selección de facturas y tickets con texto inglés. El lote tiene 25 archivos y 24 contenidos distintos. Se dejaron fuera los de idioma dudoso. Coincide parcialmente con el [proyecto de PyTesseract](https://github.com/adu-CS/Receipt-Dataset-OCR_PyTesseract). |
| IN1 · [Bill Receipt Dataset](https://github.com/sidb98/Bill-Receipt-Dataset/tree/e20ef0938cfe9f32464cc6492ef9e3e5d46415fe/Processed%20Bills) | **13** | Ejemplos revisados de comercios en India, con impuestos GST. El repositorio tiene 454 JPG/PNG procesados y [99 HEIC](https://github.com/sidb98/Bill-Receipt-Dataset/tree/e20ef0938cfe9f32464cc6492ef9e3e5d46415fe/Raw%20Bills) sin filtrar. Algunos HEIC son formularios. Evitar sumar ambas carpetas. |
| [RVL-CDIP Invoice](https://huggingface.co/datasets/chainyo/rvl-cdip-invoice) · [cinco archivos Parquet](https://huggingface.co/datasets/chainyo/rvl-cdip-invoice/tree/main/data) | **19.947** filas | Escaneos históricos de la clase factura. El conjunto incluye otros comprobantes contables. Filtrar por tipo e idioma. La [versión con campos automáticos](https://huggingface.co/datasets/Navneetkumar11/rvl-cdip-invoice-extracted) reutiliza esas páginas. Comprobar los derechos de las imágenes originales. |
| [Receipts OCR](https://huggingface.co/datasets/docjay131/receipts-ocr-dataset) · [archivo](https://huggingface.co/datasets/docjay131/receipts-ocr-dataset/tree/main/data) | **230** | Fotos JPEG y JSON con cantidades, precios, subtotal, impuesto, propina y total. Gemini generó las etiquetas. Contrastar con SRD antes de separar conjuntos. MIT según la ficha. |
| [SROIE corregido](https://huggingface.co/datasets/jsdnrs/ICDAR2019-SROIE) | **987** | Tickets escaneados en inglés. Comercio, dirección, fecha, total y transcripciones con regiones. CC BY 4.0 según la ficha. |
| [WildReceipt](https://mmocr.readthedocs.io/en/dev-1.x/user_guides/data_prepare/datasetzoo.html#wildreceipt) · [archivo TAR](https://download.openmmlab.com/mmocr/data/wildreceipt.tar) | **1.740** en el [artículo](https://arxiv.org/abs/2103.14470) | Recibos en inglés con campos localizados. Comprobar la versión y los derechos del archivo antes de usarlo. |
| [Open Prices](https://huggingface.co/datasets/openfoodfacts/open-prices) | Variable | Filtrar `proof_type = RECEIPT`, agrupar por `proof_file_path` y concatenar la ruta con `https://prices.openfoodfacts.org/img/`. Confirmar idioma visualmente. Revisar las condiciones para imágenes aparte de la base. |
| [RealKIE-FCC-Verified](https://huggingface.co/datasets/amazon-agi/RealKIE-FCC-Verified) | **75** documentos | Evaluación en inglés con páginas de imagen y líneas agrupadas. Reservar para una evaluación separada. No se ha acreditado que todas las páginas procedan de papel. CC BY-NC 4.0 para la edición. |
| [Kled](https://huggingface.co/datasets/useKled/retail-receipts) · [Centific](https://data.centific.com/dataset/36e6323f-63d8-4d0a-b0e9-04de75728030) | Bajo solicitud | Kled ofrece fotos de celular, entre ellas español e inglés. Centific ofrece capturas en portugués. Estas ofertas comerciales quedan fuera de los recuentos. |

## Criterios de selección

En una revisión aparte de dos colecciones se seleccionaron **338 imágenes**. Se distinguieron los recibos fotografiados de los escaneos extraídos de PDF. Esta selección incluye principalmente tickets de consumo. Para evaluar facturas con impuestos por línea hay que comprobar que cada documento tenga los campos necesarios.

| Colección | Selección | Cómo se comprobó |
| --- | ---: | --- |
| [ExpressExpense SRD](https://expressexpense.com/blog/free-receipt-images-ocr-machine-learning-dataset/) · [copia consultada](https://github.com/yasuf/model-benchmarks-1/tree/11f7ca9a4e82df1147ed4f98fb956a86935f5865/images/receipt_dataset) | **180** capturas de recibos en inglés | La fuente anuncia 200. La copia tenía 196 JPEG con nombre numérico. Se excluyeron 16 por similitud, privacidad, tipo de comprobante o dudas de lectura. Hay fotos con fondo y recortes ajustados. La fuente declara MIT. [Anotación alternativa de las mismas capturas](https://zenodo.org/records/13688441). |
| [My Receipts de Jens Walter](https://github.com/JensWalter/my-receipts/tree/0b875ba0d5e50b9dda57c33dceb253a3503b9241) | **158** escaneos | 20 de España, 108 de EE. UU., 16 de Canadá y 14 del Reino Unido. CC0 según el autor. Se conservó la imagen de la primera página y se omitió el texto OCR invisible. |

**Control de los PDF.** Se inspeccionaron 289 archivos y 369 páginas. Para aceptar una página se exigió una sola imagen que cubriera al menos el 97 % del área, sin texto visible ni dibujos vectoriales añadidos. Pasaron 356 páginas. Tras elegir primeras páginas y deduplicar por contenido quedaron 243 candidatas. Se revisaron las miniaturas y se descartaron, entre otros, pases de transporte, documentos de idioma dudoso, posibles duplicados y registros con información de clientes. No se convirtieron PDF de texto a imagen para aumentar el recuento.

En 46 capturas de SRD el lado mayor mide menos de 600 píxeles. Separarlas permite evaluar el efecto de la baja resolución. Revisar identificadores, códigos QR, nombres y datos de pago antes de utilizar cualquier documento.

## Controles para el entrenamiento

1. **Identificar la factura.** Agrupar por emisor, número, fecha e importe. Conservar juntas las tomas del mismo papel. Comprobar también si un mismo comercio o formato aparece en varios conjuntos.
2. **Validar las etiquetas.** Para evaluar cabecera, artículos, impuestos y total, marcar por separado lo visible, lo ausente y lo ilegible. Un dato sin etiqueta no equivale a cero. Las etiquetas automáticas requieren revisión humana.
3. **Separar fotos, escaneos y tipos documentales.** Informar resultados de facturas y tickets por separado. Retener las imágenes borrosas para medir cuándo el modelo debe pedir otra captura.
4. **Controlar procedencia.** Se descartaron XML, recibos sintéticos, plantillas y PDF de texto. [AutoExpensa](LATAM.md#perú) quedó fuera tras encontrar 212 contenidos distintos en 249 JPEG y páginas de aspecto digital en la muestra. La [colección brasileña de Tech4Humans](https://huggingface.co/datasets/tech4humans/br-doc-extraction) mezcla identificaciones y facturas, reutiliza datos de Portugal y contiene variantes generadas por aumento de datos. No se cuenta como fuente nueva de fotos.

## English summary

This guide links to real invoice and receipt images in Spanish, Portuguese and English. The country tables identify 302 selected files across public projects. A separate review covered 180 restaurant receipt captures and 158 scans extracted from image-based PDFs. Counts refer to files, and multiple views may represent one purchase. Larger datasets are listed separately. Check each source’s terms and privacy requirements before training. WarThoth hosts the catalog only.
