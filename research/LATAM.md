# Facturas y recibos de América Latina por país

**47 fuentes en 11 países** · 23 de diciembre de 2026 · [35 países de América](AMERICAS.md) · [Catálogo internacional](DATASETS.md) · [Otros países y territorios](#otros-países-y-territorios) · [Permisos](../docs/DATASET-GOVERNANCE.md) · [English summary](#english-summary)

Para evaluar **fotos reales con sombras o inclinación**, conviene empezar por [Bolivia](#bolivia). El autor de BO01 documenta 199 fotografías de facturas manuscritas. No especifica el dispositivo de captura. Para medir la extracción de **líneas en español**, CO01 en [Colombia](#colombia) aporta 68 líneas de referencia en su primer lote de prueba. Para probar desenfoque y sombras con respuestas conocidas, se pueden usar CL01 y CL02 en [Chile](#chile).

## Cobertura por país

En **26 fuentes** la selección incluye JPG, JPEG o PNG, a veces junto con PDF. En **21** se eligieron únicamente PDF. Una imagen puede ser una foto, un escaneo o una página generada. En las filas de muestra o prueba sin origen confirmado, la extensión solo indica el formato del archivo.

| País | Fuentes | Con imágenes | Solo PDF | Prueba sugerida |
| --- | ---: | ---: | ---: | --- |
| [Colombia](#colombia) | 5 | 0 | 5 | NIT, IVA y líneas de compra |
| [Bolivia](#bolivia) | 2 | 2 | 0 | Manuscritos y baja iluminación |
| [Argentina](#argentina) | 8 | 5 | 3 | CUIT y contraste con QR |
| [Brasil](#brasil) | 7 | 4 | 3 | DANFE y cupones en portugués |
| [Chile](#chile) | 7 | 5 | 2 | Ruido visual, RUT y folio |
| [Ecuador](#ecuador) | 2 | 0 | 2 | RUC y clave de acceso |
| [El Salvador](#el-salvador) | 2 | 2 | 0 | Artículos, precios y DTE |
| [México](#méxico) | 3 | 1 | 2 | RFC, folio y montos |
| [Nicaragua](#nicaragua) | 1 | 0 | 1 | Moneda y retenciones |
| [Perú](#perú) | 9 | 7 | 2 | RUC, IGV, QR y órdenes de compra |
| [Venezuela](#venezuela) | 1 | 0 | 1 | Cabecera y detalle |
| **Total** | **47** | **26** | **21** | |

**Cómo leer las fichas.** Se cuenta una fuente por proyecto. Se incluyen conjuntos anotados, lotes de evaluación y pequeños ejemplos de software. El país indica el perfil documental del proyecto o de la muestra. Los enlaces de GitHub fijan una revisión para poder repetir el recuento. Las cantidades proceden de las carpetas indicadas y de las descripciones de sus autores. No se inspeccionó cada imagen ni se confirmó que cada archivo sea una factura única.

**Estado de uso.** Las 47 fuentes están pendientes de revisión. Antes de usar datos, completar la [ficha de procedencia](../docs/DATASET-CARD.md) y documentar los permisos por operación en el entorno autorizado. La licencia del código puede diferir de la de las imágenes. En documentos reales, revisar identificadores, direcciones, QR y metadatos. Mantener los archivos fuera de WarThoth y de los servicios externos hasta autorizar el uso previsto.

## Colombia

| Fuente | Muestra seleccionada | Qué comprobar |
| --- | --- | --- |
| CO01 · [Facturas a Excel](https://github.com/pabdus/facturas-a-excel/tree/88b1d5a8e3a0a44c9752fb536db7ce7499859611/datos) | Sintético · 48 PDF | Tres lotes de 8, 20 y 20. El lote `prueba` incluye 240 campos de cabecera y 68 líneas. Comparar documentos digitales y escaneos simulados. |
| CO02 · [InvoiceIQ](https://github.com/JhonnatanZamudio/invoiceiq/tree/29172aad831be486b9a0a5ac44309a2f9737d289/data/samples) | Sintético · 13 PDF | Respuestas en `ground_truth.json` para comparar proveedor, NIT, número, fecha, subtotal, IVA y total. |
| CO03 · [ERP Invoice Validation](https://github.com/jgilreinoso/erp-invoice-validation-framework/tree/2340b400b0cdeb227a470c9b5a8663e07b7c485d/data/invoices) | Sintético · 60 PDF | Formato inspirado en facturas DIAN. Probar errores de transcripción, numeración e importes frente al registro del ERP. |
| CO04 · [Auto-Conta](https://github.com/techxplorerstore-droid/auto-conta/tree/adadacf4e5668c752960bf900b8ec21e27ea9051/samples) | Sintético · 5 PDF | Separar el NIT de su dígito de verificación y comprobar la suma de productos y el IVA. |
| CO05 · [RPA DIAN](https://github.com/Egtorres14/rpa-dian/tree/a92c87da1aa09a090155cd362cd248c9fb2de73f/muestras/pdf) | Ficticio · 10 PDF | Representaciones gráficas para probar CUFE y OCR. El autor limita el ejercicio a evaluación sin uso comercial. Excluir la copia de `original/`. |

## Bolivia

| Fuente | Muestra seleccionada | Qué comprobar |
| --- | --- | --- |
| BO01 · [Invoice Extraction Demo](https://github.com/Adalid-choque/invoice-extraction-demo/tree/4168c5bf7fd1fa3bcf9ae02b926a2532a6c198fe) | Fotos reales · 199 JPEG | Facturas manuscritas de Cochabamba con sombra, luz tenue e inclinación. El autor usa SIAT como referencia de NIT, fecha y total. Hay 134 fotos de entrenamiento, 33 de validación y 32 de prueba de una sola oficina. Revisar privacidad y posibles diferencias entre el papel y el registro. |
| BO02 · [PF R09 IDP](https://github.com/SimonLexRS/PF_R09_IDP/tree/2928eff54e094b362a294ed288d5a5a36f958fb7/datos/muestras) | Pruebas · 4 PNG, 1 JPG y 1 PDF | Comparar baja calidad, número ausente, total inconsistente y duplicado. El origen de la captura queda por confirmar. |

## Argentina

| Fuente | Muestra seleccionada | Qué comprobar |
| --- | --- | --- |
| AR01 · [Facturas argentinas](https://huggingface.co/datasets/mauroibz/facturas-argentinas) | Por plantilla · 500 JPG | Un JPG por comprobante y un archivo `facturas.json`. Incluye tipos A, B y C en cinco plantillas. Verificar la procedencia de las imágenes, las etiquetas y la licencia. |
| AR02 · [Lector de comprobantes](https://github.com/alanrod10/Lector-Comprobantes-OCR/tree/4311735268bf9edc30676d7a6cb3462ceb681ea2/eval/dataset/images) | Sintético · 30 JPG | Degradaciones visuales para ensayar la lectura de comprobantes y la extracción del CUIT. |
| AR03 · [Invoice Reading Demo](https://github.com/TomaasGonzalezzz/Invoice-Reading-Demo/tree/2d8609ade6136ecfc1a0de5ff4bfdd774d514942/demo/lote) | Ficticio · 12 JPG y 8 PDF | El lote de demostración combina formatos digitales y simulaciones de escaneo y foto. Verificar el CUIT, el folio y los montos sin mezclar variantes del mismo documento. |
| AR04 · [Cotejo](https://github.com/valentinogalfre/cotejo/tree/dbfd69ab353a02c3417135df9b5308c238d5fbe0/samples) | Sintético · 7 PNG y 2 PDF | Papel inclinado, ticket borroso, recibo sin QR y copia duplicada. Contrastar los datos del QR con el texto. |
| AR05 · [FacturasOCR IA](https://github.com/santiLongo/FacturasOCR_IA/tree/a9f2237823d7351364c47a86991191882947f759/fixtures) | Pruebas · 2 JPG y 1 PDF | Factura A en PDF, foto y recorte. Tratar las dos vistas como relacionadas y comprobar qué campos se pierden. |
| AR06 · [Cuentas a pagar](https://github.com/MorandiSantiago/cuentas-a-pagar-automatizadas/tree/0365dcdfb163b5846b8f053402b72058abdda70b/data/sample/eval) | Sintético · 40 PDF | Solo el lote de evaluación. Probar el envío a revisión de comprobantes con datos dudosos. |
| AR07 · [Doc-extract](https://github.com/EmilianoZarza/doc-extract/tree/b697df0a461dadb63fbd79b6de8bdf5d77cb422d/evals/dataset/samples) | Sintético · 30 PDF | Diez facturas, diez remitos y diez vales de combustible. Medir si el clasificador distingue las tres familias. |
| AR08 · [CargaCero](https://github.com/cargacerofacturas-star/demo-facturas/tree/aabe58597d9e1d56c21342891ad46a4586f03357/muestras) | Sintético · 8 PDF | Tipos A, B y C. Contrastar el texto con el QR de ARCA y detectar errores de CUIT, IVA y total. |

## Brasil

| Fuente | Muestra seleccionada | Qué comprobar |
| --- | --- | --- |
| BR01 · [DocAudit OCR](https://github.com/PauloHFA/Sistema-Auditoria-Fiscal-OCR/tree/447614fd6d214ae73d37bb3457003678da17893e/samples/synthetic) | Sintético · 50 PNG | Cupones para evaluar OCR en portugués, CNPJ, fechas e importes. Contar solo el lote versionado. |
| BR02 · [NF-e Intelligent Extraction](https://github.com/luisfelipebp/nfe-intelligent-extraction/tree/de6ab2f6efed0d7c2fc62e2b2d8b6900790ad16c/dataset_generation) | Sintético · 10 JPG y 5 PDF | Cinco documentos con imagen limpia y degradada. Mantener el PDF y ambas imágenes en la misma partición. |
| BR03 · [Receipt Extractor](https://github.com/fabiofsrj/receipt-extractor/tree/55036f695025da5e3ee2560772f5ff404d5bf11b/eval/dataset) | Sintético · 2 PNG | Dos cupones NFC-e con siete ítems en conjunto. Prueba pequeña de cantidades y precios. |
| BR04 · [NF Scan](https://github.com/kaw7nn/nf-scan/tree/482f9a5711dbcd21247c52d7a62345b01dd92721/tests/fixtures) | Sintético · 1 PNG y 2 PDF | DANFE con texto y como imagen. Verificar la asociación del valor con la etiqueta de la misma línea. |
| BR05 · [BrazilFiscalReport](https://github.com/Engenere/BrazilFiscalReport/tree/b675451a38f1d782b3dd7800224da8f4456cd218/tests/generated) | Generado · 58 PDF seleccionados | En `danfe` hay 37 archivos, en `danfce` hay 11 y en `danfse` otros 10. Comparar bienes, consumo y servicios. Las variantes de impresión pueden repetir la misma operación. |
| BR06 · [Invoice Verifier](https://github.com/suhlimakz/invoice_verifier/tree/c04e77692b6cbce178eed939e1c844481fbf89d7/data/notas_fiscais/siagri-erp/pdf_textual) | Sintético · 12 PDF | Auditoría frente a una planilla. Dos casos incluyen errores deliberados para comprobar el manejo de fallos. |
| BR07 · [NotaFlow](https://github.com/pikachuzinn/notaflow/tree/172c3d3e425feb550addc9819fc9c44a9a77d38e/dados_exemplo) | Sintético · 12 PDF | Facturas para extraer y validar campos antes de registrar. Separar datos calculados de los visibles. |

## Chile

| Fuente | Muestra seleccionada | Qué comprobar |
| --- | --- | --- |
| CL01 · [COMAND-IA](https://github.com/FerGodoyM/ocr-boletas-sarsa/tree/455057fd28be990fb6ffef285425e7ba30dfc9f5/boletas) | Sintético · 200 PNG | Boletas con respuestas JSON y distintos niveles de ruido. Comparar campos manteniendo constante el tipo de ruido. |
| CL02 · [DocuScan IA](https://github.com/DanielVC-DEV/docuscan-ia/tree/854032c2a82819711ecc40e7ceb2912b73b5ea37/datos) | Sintético · 62 JPG | 60 imágenes de evaluación con sombras, inclinación y desenfoque, más dos ejemplos de mala calidad. Comprobar RUT, folio y total. |
| CL03 · [OCR de boletas chilenas](https://github.com/chechoreyes/ocr-boletas/tree/da6f7f24a97905defc7a4908ec3a6becb46a7033) | Muestra · 2 JPEG | La carpeta `boletas` permite estudiar el recorte y la lectura por franjas. Falta verificar origen, permisos y anotaciones. |
| CL04 · [Clasificador de facturas](https://github.com/liz-dev99/clasificador-facturas-con-ia/tree/f2cb421f76ced163382a511ce2b0d033a8838f02/ejemplos) | Ficticio · 3 PNG | Distinguir factura y boleta, extraer RUT y revisar totales. |
| CL05 · [Rendición de gastos](https://github.com/vtomasv/rendicion-computer-use-novnc/tree/b7cc95193b6e4ce4efa6db13da4f8d73acf5018e/samples) | Simulación · 3 PNG | Boletas en pesos chilenos para probar montos y excepciones. Evitar contar las copias de la interfaz. |
| CL06 · [Extractor de facturas](https://github.com/Kumilau/extractor-facturas-pdf/tree/2dcb279fa5d661b5f39eaf05202376111941d027/facturas_ejemplo) | Sintético · 13 PDF | Doce facturas y una cotización de control. Evaluar neto, IVA, total y detalle sin convertir la cotización en una factura. |
| CL07 · [Asistente DTE](https://github.com/appsowner/ai-demo-dte/tree/416d805a75993bc0442868bd776439cd2674aa40/n8n/pruebas) | Sintético · 2 PDF | Una factura de control y otra con una instrucción incrustada. Comprobar que el extractor trate el contenido como datos. |

## Ecuador

| Fuente | Muestra seleccionada | Qué comprobar |
| --- | --- | --- |
| EC01 · [RIDE para Odoo](https://github.com/fernanjps/odoo-rpa-edge-ai-ingest/tree/178980155a02610d10133802ca38014465de8b9c/dataset-samples) | Sintético · 5 PDF | Muestras de representaciones impresas y manifiesto de referencia. El generador contempla un lote mayor que los PDF incluidos. |
| EC02 · [IAGEN-FC](https://github.com/Sjac1/IAGEN-FC/tree/72d159dd700c6cb7409a66e0cae9454a573c1993/casos) | Ficticio · 5 PDF | Un caso normal, datos ausentes, una suma incorrecta, una página vacía y texto que intenta alterar la extracción. Comprobar la abstención. |

## El Salvador

| Fuente | Muestra seleccionada | Qué comprobar |
| --- | --- | --- |
| SV01 · [FacturaLens](https://github.com/jhoel404/FacturaLens/tree/e48f15eec3d410946ff592cacdec133e2f4bbdd9/ejemplos) | Ficticio · 1 PNG, 1 JPG y 2 PDF | Facturas y recibo para comparar productos y precios en distintas presentaciones del documento. |
| SV02 · [DocuFlow](https://github.com/GerardoAmaya/docu-flow/tree/50980563ef2c2cdd5205b829a465edd509debeac/fixtures/invoices) | Sintético · 8 JPG y 4 PDF | Fotos y escaneos simulados con referencia en `fixtures/ground_truth.json`. El proyecto admite varios perfiles. Filtrar por país antes de medir campos de un DTE salvadoreño. |

## México

| Fuente | Muestra seleccionada | Qué comprobar |
| --- | --- | --- |
| MX01 · [Río Claro](https://github.com/dieterhp/proyectoiarb/tree/414f7428218c79621231be9a6f8d31034d4a1065/rioclaro-app/data/facturas) | Sintético · 2 JPG y 6 PDF | Casos de imagen borrosa y foto inclinada. Evaluar proveedor, folio y total por separado. |
| MX02 · [Procesador de documentos](https://github.com/DanielNovoa553/procesador-documentos-ia/tree/6b16a475da3e23b24797d3ca660ca8d339e06c5e/data/facturas_dificiles) | Sintético · 4 PDF | CFDI escaneado, documento girado, RFC ausente e IVA cero. Distinguir el cero de un valor ausente. |
| MX03 · [Expense Reconciler](https://github.com/celotts/expense-reconciler-mvp/tree/0d4b56752abe80ed63e7e94a89bda4e787e69288/test-files) | Pruebas · 4 PDF en la raíz | Tres facturas y un ticket. En `set-digitalizacion` hay casos adicionales de duplicación, corrupción y extensión incorrecta. Comprobar el contenido antes de aplicar OCR. |

## Nicaragua

| Fuente | Muestra seleccionada | Qué comprobar |
| --- | --- | --- |
| NI01 · [AutoFinOps NI](https://github.com/NormanSMA/autofinops-rpa-engine/tree/577bbb38f1610e7af77e639e89aff1f0b75f17d6/sample_invoices) | Ficticio · 18 PDF | Probar RUC, moneda, IVA y retención de IR. Conservar separadas la lectura del importe y la conversión entre dólares y córdobas. |

## Perú

| Fuente | Muestra seleccionada | Qué comprobar |
| --- | --- | --- |
| PE01 · [AutoExpensa](https://github.com/nando2001alv/EstractorBoletasFacturas/tree/8fad06d68a8f222ed47f0bad6351d8144f2f26fa) | Imágenes · 249 JPEG | Hay 218 archivos en `imagenes` y 31 en `imagenes-de-prueba`. El autor describe 40 facturas etiquetadas a mano. Hay que cruzar los identificadores y buscar duplicados antes de usar las etiquetas. |
| PE02 · [Benchmark de comprobantes peruanos](https://github.com/Kembec/benchmark-comprobantes-peru/tree/8ba8aa173083316e1fccf3acc639c1e8b3be4917/public/investigacion/benchmark-comprobantes) | Sintético · 4 JPG de muestra | El estudio describe 40 comprobantes. Esta revisión contiene cuatro imágenes de muestra. Revisar RUC, IGV y moneda por plantilla. |
| PE03 · [OCR NLP de documentos peruanos](https://github.com/fgeronimoc/ocr-nlp-documentos-peruanos/tree/92dc15be34da259640605d56c4e6ceee35b22bbd/dataset/raw) | Muestra · 10 PNG | Cinco boletas y cinco facturas. Contrastar las dos familias en la extracción de RUC, fecha y montos. Procedencia de las capturas por confirmar. |
| PE04 · [FacturaFlash](https://github.com/Erics-20/facturaflash/tree/807bd17605f10ca97d58989c5e3971cd67d54ec0) | Muestra · 9 JPG | En `data/samples` hay seis ejemplos marcados con QR y tres sin QR. Comparar la cobertura de la cabecera. Revisar la procedencia antes de usar. |
| PE05 · [Facturas AI Processor](https://github.com/cvilcatoma/facturas-ai-processor/tree/140afa3129d5ff964239637eb812fc8be21d3ff0) | Muestra · 2 PNG, 2 JPEG y 1 PDF | La carpeta `facturas de ejemplo` permite probar varias entradas para RUC e IGV. Se desconoce la relación entre las versiones. |
| PE06 · [FactugenIA](https://github.com/Cesar-HC/FactugenIA/tree/2f9d1a458d782cafdd746c6d1e3c0c16a9755c7e/data/raw_invoices) | Sintético · 2 PNG y 8 PDF | Compras de construcción, servicios y maquinaria en soles. Incluye un reenvío y montos anómalos. |
| PE07 · [Réplica de cuentas por pagar](https://github.com/marmar1528/TPI-REPLICACION-ARTICULO/tree/2d2d1d2d0b5933e97f6d813bc777799cd5690380/dataset_facturas) | Sintético · 10 PDF | Prueba del paso de factura a registro contable de una pyme. No extrapolar a proveedores desconocidos. |
| PE08 · [Revisor de comprobantes](https://github.com/chikiyu/revisor-comprobantes/tree/5c700c4eb3bf8fe9aca5b9bd0ae7af415e2b49a7/ejemplos) | Ficticio · 3 PDF | Un caso válido, otro con IGV incorrecto y otro con RUC inválido. Separar error de lectura y error del documento. |
| PE09 · [Cruce de tres vías](https://github.com/O-Chavx/Presentacion_StartUp/tree/dc6ee5ec9d95735a070c7411dd9cb56669148d4e/data/ejemplos) | Pruebas · 8 PNG y 8 PDF de facturas | Ocho expedientes con `factura.pdf` y `factura_foto.png`. Mantener juntas ambas vistas. Para la conciliación también hay órdenes de compra y guías de remisión. |

## Venezuela

| Fuente | Muestra seleccionada | Qué comprobar |
| --- | --- | --- |
| VE01 · [Facturas Automation](https://github.com/DavidPrz22/Facturas-automation/tree/efd548ac17189938cb3d17e0c101b8c836c06783/Invoices) | Sintético · 5 PDF | Comprobantes comerciales y salidas de ejemplo de cabecera y detalle. Comparar las filas y los importes con el documento. |

## Otros países y territorios

La búsqueda abarcó 20 países latinoamericanos y Puerto Rico. En los siguientes casos se localizaron guías o ejemplos de formato. Estas referencias quedan fuera de las 47 fuentes y sirven para identificar campos antes de buscar muestras locales.

| País o territorio | Referencia de formato | Para qué sirve |
| --- | --- | --- |
| Costa Rica | [CNFL](https://luzydiversion.cnfl.go.cr/recursos/docentes/Recurso2/identificacin_de_datos_en_las_facturas_elctricas.html) | Ubicar el consumo y los importes en una factura eléctrica. |
| Guatemala | [Universidad Rafael Landívar](https://elearning.url.edu.gt/pluginfile.php/784/mod_folder/content/0/Guia%20para%20llenado%20de%20facturas%20Final%20Final.pdf#page=5) | Comparar facturas horizontales con columnas de cantidad, descripción y total. |
| Honduras | [UNITEC, anexo 8](https://repositorio.unitec.edu/server/api/core/bitstreams/a22d4c29-9da8-4f46-90bb-fcb13c4d6b2d/content#page=103) | Distinguir una cotización de una factura en un expediente. |
| Panamá | [Naturgy Panamá](https://www.naturgy.com.pa/hogar/servicio-cliente/conoce-tu-factura/) | Reconocer las secciones de una factura de energía. |
| Paraguay | [DNIT, ejemplo de KuDE](https://www.dnit.gov.py/documents/20123/426208/Presentacion%2BSIFEN.pdf/fa2fe893-6ba9-c9e5-1682-7a5f3b5c7fa3?t=1687306988723#page=10) | Estudiar la representación impresa de la factura electrónica. |
| República Dominicana | [DGII, modelos de e-CF](https://dgii.gov.do/cicloContribuyente/facturacion/comprobantesFiscalesElectronicosE-CF/Documentacin%20sobre%20eCF/Informe%20y%20Descripci%C3%B3n%20T%C3%A9cnica/Representaci%C3%B3n%20Impresa%20%28Modelos%20ilustrativos%29.pdf#page=3) | Comparar representaciones impresas de comprobantes electrónicos. |
| Uruguay | [Gobierno de Uruguay, ejemplo de UTE](https://www.gub.uy/ministerio-vivienda-ordenamiento-territorial/sites/ministerio-vivienda-ordenamiento-territorial/files/2021-08/Manual%20de%20Uso%20y%20Cuidado%20de%20la%20Vivienda%20%28Manual%20de%20referencia%29.pdf#page=20) | Ubicar los datos del suministro y el importe del período. |
| Puerto Rico | [LUMA](https://lumapr.com/tu-nueva-factura/) | Comparar la disposición de campos de la factura eléctrica. |
| Cuba | [Gaceta de 2021, modelo SC-2-12](https://www.directoriocubano.com/servicios/gaceta-oficial/2021/ordinaria/37/) | Descripción histórica de cantidad, unidad, precio, importe y moneda. Sigue pendiente una colección visual. |
| Haití | [CROSE, ejemplo de factura de venta](https://solidaridadsi.org/files/2024-05/iii-1-9-plan-de-gestion-de-unidades-de-transformacion-de-cereales-compressed.pdf?8b8ace9d0a=#page=33) | Estudiar la estructura en francés y los importes en gourdes. El manual incluye un modelo de factura y otro de recibo. |

## Dónde buscar más fotografías

- **Colombia.** Las cinco selecciones colombianas contienen PDF ficticios. En [Open Prices](https://huggingface.co/datasets/openfoodfacts/open-prices) se puede buscar por `proof_type = RECEIPT`, moneda y ubicación del comercio. Confirmar el país, agrupar por comprobante y revisar los permisos antes de incorporar una foto. Sigue pendiente conseguir facturas colombianas reales con detalle e impuestos por línea.
- **Brasil.** La [Câmara dos Deputados](https://dadosabertos.camara.leg.br/howtouse/2023-12-26-dados-ceap.html) documenta el campo `urlDocumento` para comprobantes de gastos. El [lector de notas fiscales de Gugaio](https://huggingface.co/datasets/gugaio/notas-fiscais/blob/main/notas-fiscais.py) describe imágenes con cajas y etiquetas. Falta confirmar el acceso a los archivos y sus condiciones de reutilización. La muestra de HumynLabs se cuenta una sola vez en el [catálogo internacional](DATASETS.md#facturas-y-servicios).
- **Perú.** [Facturas S20](https://huggingface.co/diegodamian/facturas-s20-gemma-4-e2b-litertlm) documenta 120 fotos reales de 19 emisores. El autor mantiene el conjunto privado. La separación por emisor sirve como referencia metodológica.

## Preparar una evaluación

1. **Definir la unidad.** Asignar un identificador a cada operación y vincular sus fotos, recortes, escaneos, PDF y XML. En PE09, por ejemplo, las dos vistas de cada factura pertenecen a un mismo grupo.
2. **Comprobar la respuesta de referencia.** Registrar el campo visible y su ubicación. Separar el total impreso del calculado y el impuesto de cada línea del resumen. Si falta la etiqueta de un campo, excluirlo de esa métrica y contar la ausencia.
3. **Separar antes de entrenar.** Mantener juntos los documentos del mismo emisor y plantilla. Reservar emisores nuevos para prueba y publicar resultados por país, familia y modalidad de captura solo cuando esté permitido. Informar por separado las fotos reales y las simulaciones.
4. **Registrar la decisión.** Seguir el [protocolo](README.md), los [criterios de evaluación](../docs/BENCHMARK.md) y el [seguimiento de fuentes](https://github.com/jmmana/WarThoth/issues/18). Las cantidades de este catálogo describen material de terceros. Las mediciones de WarThoth se documentan en el [registro de resultados](RESULTS.md).

## English summary

This directory covers 47 sources across 11 Latin American countries. The selected files include images for 26 sources and only PDFs for 21. Bolivia provides a lead for handwritten invoice photos, Colombia for synthetic line items and Chile for simulated capture defects. The directory includes small software examples. Each use requires a separate permissions and privacy review.
