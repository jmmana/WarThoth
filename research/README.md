# WarThoth Research

**Protocolo en preparación** · [Resultados](RESULTS.md) · [Artículo](MANUSCRIPT.md) · [Diez candidatos](MODELS.md) · [Épica de investigación](https://github.com/jmmana/WarThoth/issues/16) · [English summary](MANUSCRIPT.md#abstract)

**[Fotos y escaneos reales de facturas y recibos](REAL-IMAGES.md)** · Fuentes en español, inglés y portugués con enlaces a imágenes, anotaciones y condiciones de uso.

WarThoth busca entrenar un modelo propio que extraiga datos de documentos empresariales en equipos locales. El primer experimento estudia facturas. Las órdenes de compra siguen siendo una prioridad del producto y tendrán su propia evaluación de cantidades solicitadas, fechas y condiciones de entrega.

**Pregunta principal.** Con un mismo límite de errores críticos, ¿qué proporción de facturas de emisores y formatos desconocidos puede procesar un modelo compacto después de aprender de varios modelos y de ejemplos verificados?

Ninguna arquitectura, cifra de precisión ni cantidad de parámetros está confirmada. El objetivo de distribución es un único modelo especializado que funcione sin los docentes y sin suscripciones. El Engine seguirá validando los importes y los perfiles JSON.

## Del documento al modelo propio

~~~mermaid
flowchart TD
    A["Fuentes autorizadas"] --> B["Separación por factura y grupos"]
    B --> C["Entrenamiento"]
    B --> D["Validación"]
    B --> E["Prueba reservada"]
    C --> F["Propuestas de varios modelos"]
    C --> G["Etiquetas verificadas"]
    F --> H["Revisión de campos y filas"]
    G --> H
    H --> I["Ajuste del modelo WarThoth"]
    D --> J["Selección y umbral de revisión"]
    I --> J
    J --> K["Configuración congelada"]
    E --> L["Evaluación independiente"]
    K --> L
~~~

Los docentes ayudan a crear ejemplos revisados. El entrenamiento ajustará una base con licencia compatible mediante [LoRA](https://arxiv.org/abs/2106.09685) u otro método viable. Si se usan adaptadores, se identificará la base exacta que necesitan. La ficha distinguirá el trabajo de WarThoth del preentrenamiento original. Entrenar una base desde cero quedará fuera de este primer estudio.

## 1. Uso de datos

| Entorno | Entradas admisibles | Salidas |
| --- | --- | --- |
| Abierto y reproducible | Documentos ficticios independientes y fuentes con permisos adecuados para el uso concreto | Procedimiento, evaluación y artefactos que se puedan compartir. Kaggle se limita a esta pista. |
| Restringido | Solo fuentes habilitadas para la operación concreta dentro del entorno autorizado | Almacenamiento separado. La divulgación de estadísticas, predicciones, adaptadores y pesos se revisa por separado. |

La pista abierta se construye directamente desde una base apta y datos autorizados para divulgación. Se evita incorporar derivaciones privadas por medio de etiquetas docentes, plantillas copiadas o puntos de control intermedios. Ninguna autorización para entrenar implica por sí sola permiso para transferir documentos a terceros, publicar resultados o distribuir pesos. Véase [gobernanza de datos](../docs/DATASET-GOVERNANCE.md).

## 2. Preparación y evaluación sin filtraciones

1. **Inventario.** Medir por separado emisores, receptores, plantillas, emisores por plantilla, período, moneda, páginas, número de líneas, impuestos, PDF nativo, foto y escaneo. Calcular concentración por grupo para distinguir diversidad de volumen.
2. **Identidad documental.** Detectar duplicados, páginas repetidas y representaciones de una misma factura. El XML, PDF, fotos, recortes y reimpresiones asociados se asignan juntos antes de cualquier aumento de datos.
3. **Particiones.** En la prueba más exigente mantener fuera del entrenamiento a emisores y plantillas de prueba. Para ello agrupar las componentes conectadas por esos atributos y por duplicados. Si hay una componente dominante, presentar ensayos separados por emisor y por plantilla e informar el solapamiento restante. Con pocos grupos independientes, rotar el grupo excluido, seleccionar dentro del resto y comunicar la dispersión entre grupos. Una prueba temporal adicional sirve para detectar cambios de formato.
4. **Referencia.** Si hay un XML correspondiente, comprobar identidad, moneda, totales y correspondencia de líneas. La [DIAN distingue el XML y su representación gráfica](https://www.dian.gov.co/Prensa/Paginas/NG-Como-identificar-una-factura-electronica.aspx). Evaluar como extracción visual solo los datos observables en la página. En la prueba visual se excluyen XML adjuntos, texto oculto y metadatos que revelen respuestas. Anotar por separado ausente, ilegible, no aplicable y derivado. Dos revisores independientes resuelven el conjunto de referencia y documentan desacuerdos.
5. **Piloto.** Empezar con un objetivo de 500 documentos diversos de desarrollo si hay cobertura suficiente. Estimar el coste, la prevalencia de errores y el número de grupos necesarios para la precisión estadística deseada. Reservar la prueba final fuera del piloto. Un piloto sin errores observados no demuestra riesgo cero.

### Entrenamiento con y sin XML

El piloto empieza con facturas en español. El XML es una fuente opcional de etiquetas. Los modelos docentes ayudan a preparar ejemplos de entrenamiento tanto si hay XML como si falta. El objetivo es que WarThoth pueda leer una foto por sí sola. Para comprobarlo, la prueba visual entrega al modelo únicamente las páginas visibles.

**Facturas emitidas y recibidas.** Registrar el sentido de la operación desde la perspectiva de quien aporta el documento. Si aparece en ambos lados, contar una sola factura y mantener todas sus copias en la misma partición. Medir emisores y plantillas únicos por grupo. Limitar en el muestreo el peso de formatos repetidos y documentar cómo se eligió la mezcla de países, idiomas y tipos de captura.

| Entrada autorizada | Cómo preparar la referencia de entrenamiento |
| --- | --- |
| ZIP con uno o varios documentos | Inventariar el contenido dentro del entorno autorizado. Si hay XML, comprobar que corresponde al PDF o la imagen por emisor, número, moneda, importes y líneas. Revisar pares ambiguos. Conservar los documentos visuales sin pareja para la ruta sin XML. |
| PDF o foto con XML verificado | Contrastar el XML y las propuestas de los docentes con la página. Validar cabecera, detalle e impuestos por línea y por documento. Excluir de la supervisión visual los valores que solo aparecen en el XML. |
| Foto, escaneo o PDF sin XML de cualquier país | Partir de anotaciones autorizadas cuando existan. Varios docentes proponen campos y filas. Revisores resuelven discrepancias y auditan coincidencias contra la imagen. Si un importe resulta ilegible, conservar ese estado y evitar inferirlo del total. |
| Recibos, órdenes de compra y otras familias | Preparar ejemplos por [perfil documental](../docs/DOCUMENT-MODEL.md). Verificar, por ejemplo, el importe pagado en un recibo y las cantidades solicitadas en una orden. Mantener referencias y evaluaciones independientes para cada familia. |
| Documentos sintéticos | Generar páginas desde datos ficticios conocidos y verificar qué campos quedaron visibles. Registrar plantilla y semilla. Separar sus resultados de los obtenidos con originales reales. |

Para el entrenamiento, incluir fotos reales y [variantes con deterioros simulados](../docs/BENCHMARK.md#fotos-reales-y-documentos-deteriorados) solo en la partición asignada. Registrar en la ficha del conjunto qué variantes se usaron y con qué frecuencia.

**Prueba independiente.** Reservar fotos reales sin XML y documentos de emisores nuevos antes de consultar a los docentes. Los revisores de prueba trabajan sin predicciones de los modelos. Comparar el ajuste con y sin etiquetas docentes sobre las mismas imágenes. Desglosar los resultados según exista o no XML de referencia. Cuando falte un grupo, registrar la brecha de cobertura.

## 3. Comparación y selección

El [inventario de modelos](MODELS.md) distingue lectura de páginas de extracción semántica. Definir las condiciones de entrada antes de medir. Registrar la versión de cada modelo, los componentes auxiliares, la semilla, el lote, la resolución, los límites de salida, el hardware y el tiempo de todo el proceso.

| Experimento | Qué se mantiene fijo | Qué se aprende |
| --- | --- | --- |
| Referencia de texto nativo u OCR con reglas | Mismos documentos y perfiles | Qué problemas exigen realmente un modelo especializado |
| Candidatos por separado | Esquema, entrada y presupuesto por modalidad | Qué modelos cometen errores complementarios |
| Alumno base, ajuste supervisado y ajuste con docentes | Arquitectura, separación y presupuesto de entrenamiento | Cuánto aporta el ajuste y cuánto aportan los docentes |
| Retirada de un docente cada vez | Alumno y muestra de entrenamiento comparables | Qué fuente de etiquetas añade valor |
| Alumno local frente a conjunto y segunda lectura selectiva | Mismas facturas, umbral elegido en validación por sistema para el mismo límite de riesgo | Cuánta calidad y tiempo ahorra o pierde el despliegue individual |

**Decisión previa a la prueba.** Definir el riesgo máximo admisible, la memoria disponible y el tiempo por página antes de analizar el resultado final. Entre los sistemas que cumplan esos límites en validación, elegir el que automatice más facturas. En caso de empate, preferir menor coste. Congelar la configuración y medirla una vez en el conjunto reservado. Si no se cumple el objetivo, informar la brecha y conservar la revisión humana. Cualquier modificación posterior se registra como exploratoria hasta una nueva prueba independiente.

## 4. Métricas

- **Cobertura automática** = documentos aceptados automáticamente / documentos elegibles. Las abstenciones y fallos técnicos siguen en el denominador.
- **Riesgo de aceptación** = aceptados con al menos un error crítico / aceptados automáticamente. Si no se acepta ninguno, el riesgo queda sin estimar.
- **Campos críticos** incluyen identificación de emisor y receptor, número, moneda, cantidades, importe por línea, bases, impuestos, retenciones y total según corresponda. Separar coincidencia exacta y normalizada. Conservar el valor original. Redondear según la unidad menor y las reglas fijadas por perfil.
- **Filas e impuestos.** Emparejar filas uno a uno por referencia de línea cuando exista y, en su defecto, por código, descripción normalizada y orden con una regla fija para empates. Una fila omitida o duplicada cuenta como error. Calcular precisión, exhaustividad y F1 de filas completas. Comparar tributos por ámbito, línea, tipo, base, tarifa e importe. Distinguir resumen de cabecera y cargo adicional para evitar doble contabilización.
- **Desempeño operativo.** Medir campos sin respaldo, evidencia localizada, JSON válido, conciliación, revisión humana, latencia mediana y p95, RAM y VRAM máximas. Conservar los fallos de lectura y de memoria.
- **Incertidumbre.** Informar totales, denominadores y promedios por emisor y formato. Para diferencias pareadas con suficientes grupos independientes, estimar intervalos del 95 % remuestreando grupos completos. Con escasos grupos, detallar variación por partición y evitar extrapolaciones poblacionales. Divulgar solo agregados autorizados.

**Ejemplo ficticio.** De 100 facturas se aceptan 80. Una tiene dos líneas de impuestos intercambiadas aunque el total cuadra. La cobertura es 80 % y el riesgo observado es 1/80 = 1,25 %. La conciliación por sí sola no habría detectado la asociación incorrecta.

## 5. Ampliación internacional

El [índice de los 35 países de América](AMERICAS.md) separa colecciones de documentos y referencias de formato. Incluye un [ejemplo de Belice](AMERICAS.md#cuando-el-total-cuadra-y-una-línea-falla) para comprobar qué ocurre cuando el total concuerda y una línea contiene una diferencia.

El [catálogo latinoamericano por país](LATAM.md) reúne 47 fuentes en 11 países y documenta las zonas sin cobertura confirmada. El [catálogo internacional](DATASETS.md) compara 37 referencias para recorte, OCR y extracción de cabeceras, filas e impuestos. Ambos identifican variantes que conviene mantener en la misma partición.

La selección inicial de esta tabla se conserva para seguir los permisos de cada fuente en [R02](https://github.com/jmmana/WarThoth/issues/18). Las dos primeras ya figuran en los catálogos.

| Fuente por revisar | Uso potencial | Límite |
| --- | --- | --- |
| [Facturas argentinas](https://huggingface.co/datasets/mauroibz/facturas-argentinas) | Imágenes JPG y JSON, comprobantes A, B y C | La ficha no aclara la licencia. Excluir hasta confirmar los permisos necesarios. |
| [Brazilian Bills and Invoices](https://huggingface.co/datasets/HumynLabs/Brazilian_Bills_and_Invoices_Dataset/blob/main/README.md) | Recibos y facturas en portugués, fotos y escaneos | La ficha indica CC BY 4.0 y detalla usos excluidos. Revisar procedencia, etiquetas, privacidad y condiciones antes de integrar. |
| [EuroDocBench](https://github.com/sinceaihq/eurodocbench) | Facturas sintéticas en doce configuraciones regionales, entre ellas España y Portugal | Prueba de campos de cabecera y totales. Separar de los resultados en documentos reales y de la evaluación de filas. |

Preparar un mapa de campos por país y conservar el idioma, la moneda, los formatos de fecha y separadores decimales del original junto al valor normalizado. Evaluar por separado países presentes en el entrenamiento y países reservados por completo para prueba. Informar qué combinaciones de país, idioma y familia siguen sin evidencia. No se han importado estas fuentes.

## 6. Artículo y publicación

El [manuscrito](MANUSCRIPT.md) se completará tras verificar los resultados. Para cada tabla se conservarán la definición de la métrica, la versión de la muestra, la ejecución y los límites de divulgación. Se distinguirá el material reproducible públicamente de cualquier análisis restringido. Los autores revisarán las políticas de la revista o conferencia y la compatibilidad con un preprint antes del envío.

| Trabajo | Seguimiento |
| --- | --- |
| Protocolo y criterios previos | [#17](https://github.com/jmmana/WarThoth/issues/17) |
| Fuentes, derechos y particiones | [#18](https://github.com/jmmana/WarThoth/issues/18) |
| Comparación de candidatos | [#19](https://github.com/jmmana/WarThoth/issues/19) |
| Entrenamiento del modelo propio | [#22](https://github.com/jmmana/WarThoth/issues/22) |
| Registro y reproducción de cada prueba | [#23](https://github.com/jmmana/WarThoth/issues/23) |
| Redacción y revisión | [#20](https://github.com/jmmana/WarThoth/issues/20) |
| Publicación y referencia permanente | [#21](https://github.com/jmmana/WarThoth/issues/21) |
