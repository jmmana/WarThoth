# Comparación de modelos locales para WarThoth

**Diseño del estudio · 22 de diciembre de 2026** · [Protocolo](README.md) · [Artículo en preparación](MANUSCRIPT.md) · [Ejecución prevista](https://github.com/jmmana/WarThoth/issues/19)

Queremos saber cuántas facturas se pueden entregar a un ERP sin intervención humana para un límite de error acordado. Un lector puede transcribir cada cifra perfectamente y aun así asignar el impuesto a la línea equivocada. Por eso mediremos por separado lectura, extracción y decisión de envío.

## Qué significa gratis

El escenario de referencia permite descargar pesos y trabajar en el equipo del usuario sin clave de una API de pago ni tarifa por página. Cuenta el coste de cómputo, almacenamiento, energía y revisión humana. Se registrarán minutos de GPU, memoria máxima y segundos por página. Una ejecución que exige contratar más capacidad queda fuera de la prueba gratuita. Kaggle se reserva para material apto para ese entorno y para la cuota disponible.

## Diez candidatos y una referencia sin IA

Las fichas enlazadas identifican los pesos propuestos. La columna de licencia recoge lo declarado por sus autores. Se revisarán la revisión exacta, los componentes auxiliares, los avisos y las condiciones para entrenar y redistribuir cada artefacto antes de usarlo. Los tamaños son aproximados y no incluyen necesariamente todo el proceso.

| Candidato | Tamaño | Licencia declarada | Qué queremos comprobar |
| --- | ---: | --- | --- |
| [GLM-OCR](https://huggingface.co/zai-org/GLM-OCR) | 0,9 B | MIT | Extracción directa por esquema. Verificar número, comprador, varias tarifas y JSON incompleto con inferencia directa. |
| [PaddleOCR-VL-1.8](https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.8) | 0,9 B, reconocedor | Apache-2.0 | Regiones y tablas en fotos deformadas. Medir las filas recuperadas al añadir el mismo extractor posterior. |
| [NuExtract3](https://huggingface.co/numind/NuExtract3) | 4 B | Apache-2.0 | Extracción a partir de texto o imágenes con una plantilla JSON. Probar líneas anidadas, campos ausentes y varias páginas. |
| [Xiaomi-OCR-0](https://huggingface.co/xiaomi-research/Xiaomi-OCR-0) | 0,8 B | Apache-2.0 | Comparar directamente con GLM-OCR en formularios en español. Medir confusión de totales, dígitos y asociaciones de filas. |
| [Qianfan-OCR](https://huggingface.co/baidu/Qianfan-OCR) | 4 B | Apache-2.0 | Evaluar si su análisis de disposición recupera campos en tablas con celdas combinadas y rótulos ambiguos. |
| [PP-OCRv6 small](https://huggingface.co/blog/PaddlePaddle/pp-ocrv6) | 7,7 M | [Detector](https://huggingface.co/PaddlePaddle/PP-OCRv6_small_det) y [reconocedor](https://huggingface.co/PaddlePaddle/PP-OCRv6_small_rec) Apache-2.0 | Medir el mínimo coste en CPU con reglas y posiciones de texto. Comparar con la lectura de un recorte dudoso. |
| [NuExtract 2.0 2B](https://huggingface.co/numind/NuExtract-2.0-2B) | 2 B | MIT | Estimar qué se pierde al reducir el tamaño del extractor de plantillas. Usar exactamente la edición de 2 B. |
| [Qwen3.5-2B](https://huggingface.co/Qwen/Qwen3.5-2B) | 2 B | Apache-2.0 | Control multimodal generalista sobre las mismas imágenes e instrucciones, con y sin ajuste cuando sea viable. |
| [DeepSeek-OCR-2](https://huggingface.co/deepseek-ai/DeepSeek-OCR-2) | ~3 B | Apache-2.0 | Contrastar la lectura de páginas densas y el orden de lectura con el mismo extractor posterior. |
| [IBM Granite Vision 4.1 4B](https://huggingface.co/ibm-granite/granite-vision-4.1-4b) | 4 B | Apache-2.0 | Conservar objetos y listas anidadas. IBM advierte de una posible pérdida de calidad fuera del inglés. Probar con instrucciones en inglés sobre originales en español y registrar el idioma. |

En estos nombres, **B** equivale a mil millones de parámetros y **M** a un millón. El nombre del producto es **WarThoth**. Un nombre como `WarThoth-0.9B` solo tendría sentido para un modelo de aproximadamente 900 millones de parámetros. La versión de lanzamiento, el modelo base, los parámetros ajustados y la cuantización se informan por separado.

La propuesta histórica de [LayoutLMv3 Base](https://huggingface.co/microsoft/layoutlmv3-base/blob/main/README.md) lleva [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.es). Se excluye del conjunto destinado a uso comercial con esa licencia. La licencia del repositorio de WarThoth no modifica los derechos de los pesos.

## Orden de prueba propuesto

1. **Control sin modelo generativo.** Para un PDF con texto, extraer texto nativo y posiciones con reglas. Si se recibe XML válido y correspondiente al documento, medir su lectura estructurada en una ruta independiente. Una factura evaluada como imagen nunca recibe el XML como entrada.
2. **Primera ronda.** Conservar GLM-OCR, PaddleOCR-VL-1.8 y NuExtract3. Añadir Xiaomi-OCR-0 como candidato compacto, Qianfan-OCR como especialista y PP-OCRv6 small como referencia de bajo consumo. Empezar con una muestra de desarrollo diversa y ejecutar por turnos.
3. **Segunda ronda.** Usar los cuatro candidatos restantes para contrastar las hipótesis de la tabla. Documentar toda exclusión por memoria, licencia, compatibilidad o presupuesto. Si falta una ruta, limitar la conclusión a las que se completaron.
4. **Selección.** Comparar cada sistema por separado. Para cada lector, publicar la calidad de transcripción y la calidad del JSON que logra con el mismo extractor posterior. Incluir el coste de ese extractor. Para los modelos directos, medir el JSON y verificar la evidencia en la fuente. Fijar el umbral de revisión sobre validación y congelarlo para prueba.
5. **Segunda lectura selectiva.** Probar solo en validación qué ocurre si un segundo sistema revisa los campos sin evidencia, las filas dudosas y los descuadres. Comparar el mejor sistema individual, esa ruta selectiva y la ejecución conjunta sobre las mismas facturas. Conservar la opción más ligera que cumpla el límite de riesgo y la cobertura acordados. Si persiste el desacuerdo, enviar a revisión humana.

## Entrenar con varios modelos

[Xiaomi documenta un método de consenso entre especialistas](https://huggingface.co/xiaomi-research/Xiaomi-OCR-0) para anotar texto, tablas y fórmulas. La hipótesis de WarThoth es que puede ayudar también a asociar un impuesto con su renglón. Esa extensión requiere validación.

- Los modelos docentes solo proponen etiquetas para el conjunto de entrenamiento autorizado. Comparar por campo, fila, base, tarifa e importe. Una coincidencia entre tres modelos emparentados puede repetir el mismo error.
- Dar prioridad a la evidencia visible y a una referencia verificada. Auditar una muestra de coincidencias además de los desacuerdos. Excluir valores sin respaldo. Separar las etiquetas humanas, las derivadas del XML y las propuestas por modelos.
- Comparar el mismo alumno sin ajuste, con etiquetas verificadas y con etiquetas verificadas más propuestas auditadas. Igualar presupuesto y publicar también una comparación con igual número de documentos. Nunca usar las predicciones para construir la verdad de prueba.
- El ajuste supervisado con etiquetas propuestas y la [destilación de conocimiento](https://arxiv.org/abs/1503.02531) son experimentos distintos. Registrar la señal transferida en cada caso. Medir la pérdida frente al conjunto de docentes y el ahorro al desplegar un alumno.
- El Engine conserva el contrato, el origen de cada campo y la conciliación. El número de modelos que usa un cliente queda abierto hasta medir la mejora incremental.

## Alcance de las conclusiones

Se evaluarán documentos en español y proveedores nuevos. Las métricas de [OmniDocBench](https://github.com/opendatalab/OmniDocBench) orientan la selección para lectura de páginas. La comparación de líneas toma como referencia [DocILE](https://arxiv.org/abs/2302.05658). Un resultado publicado por el fabricante en otro conjunto no determina la precisión fiscal de WarThoth. El estudio solo permite comparar las configuraciones medidas.
