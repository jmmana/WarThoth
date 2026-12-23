# 003: maestros para completar anotaciones

**Estado:** terminada el 23 de diciembre de 2026. Los maestros no cumplen el criterio de acierto y no entran en la v0.3. Esta ficha se escribió antes de tener ninguna respuesta.

## Qué se prueba

Las fotos reales de los datos públicos vienen anotadas a medias: casi ninguna trae cantidades, precios unitarios, impuestos por línea o datos del cliente. El modelo no puede aprender en fotos lo que nadie anotó. La pregunta es si varios modelos maestros pueden proponer esos campos con suficiente acierto.

| Maestro | Familia | Papel |
| --- | --- | --- |
| NuExtract3, revisión `c99dc8f5` | Qwen3.5-4B | Propone todos los campos |
| Xiaomi-OCR-0, revisión `3ab30844` | Xiaomi | Propone todos los campos, sin ver la otra respuesta |
| PaddleOCR-VL-1.8, revisión `7ce6ff8e` | PaddleOCR | Transcribe la página para confirmar los valores |

Los tres declaran licencia Apache 2.0. No se usan respuestas de modelos comerciales cerrados.

## Regla de aceptación

Un campo propuesto se añade al entrenamiento solo si:

1. Los dos maestros dan el mismo valor, o los dos dicen que no aparece.
2. La transcripción contiene el valor. No se comprueban así las fechas, la moneda ni el tipo de documento, que se escriben de otra forma.
3. En las líneas, los maestros encuentran la misma cantidad y el campo coincide en todas.
4. No contradice la anotación original, que nunca se cambia.
5. Las sumas cuadran. Si la fuente no anota ninguna línea, además un subtotal o total debe confirmarlas.

## Datos

96 documentos de entrenamiento de la v0.2: 24 ficticios de facturas, 8 recibos ficticios y 64 fotos reales públicas. Ninguno es de validación ni de prueba, y ninguno es de empresas propias. Los ficticios tienen todas las respuestas conocidas, así que permiten medir los campos que las fotos no anotan.

## Cómo se decide si funciona

Se mide en los campos cuya respuesta ya se conoce.

| Medida | Para usar los maestros en la v0.3 |
| --- | --- |
| Acierto de los campos en que coinciden los maestros | Al menos 98 % |
| Comparación con cada maestro solo | La coincidencia acierta más que ambos |
| Fotos reales que ganan al menos un campo | Al menos 50 % |

Un campo por debajo de 95 % queda fuera aunque el promedio cumpla.

## Comparación prevista para el artículo

El mismo alumno, con la misma base, los mismos documentos y el mismo presupuesto, entrenado con y sin los campos de los maestros. La diferencia medirá cuánto aportan.

## Límites conocidos

- La muestra es pequeña y buena parte de los campos medibles viene de documentos ficticios, más fáciles de leer que una foto.
- Que ambos maestros digan que un campo no aparece no se puede confirmar con la transcripción.
- NuExtract3 se ejecuta en `bfloat16`, que la GPU T4 emula.

## Fuentes nuevas preparadas

| Fuente | Contenido | Estado |
| --- | --- | --- |
| FATURA | 1.125 facturas ficticias de 45 plantillas: 900 de entrenamiento, 125 de validación y 100 de prueba, sin plantillas ni emisores compartidos | Convertida. CC BY 4.0. 114 traen líneas confirmadas por el subtotal |
| RVL-CDIP, clase factura | Unas 20.000 páginas reales escaneadas, en su mayoría de archivos de la industria del tabaco, sin campos anotados | Descargada. En una revisión de 6 páginas, solo 3 eran facturas. Un filtro de texto aceptó 224 de las primeras 1.099 leídas; en una muestra de 28 aceptadas, todas eran facturas, una de ellas proforma y otra anulada. No se midió cuántas facturas válidas descarta. Condiciones de uso por revisar; nunca se publica |
| Imágenes reales reunidas el 23 de diciembre | 158 escaneos (20 de España, 138 en inglés) y 180 capturas de recibos en inglés, más 302 imágenes enlazadas de 15 fuentes | Convertidas 475: 379 de entrenamiento y 96 de prueba, sin comercios conocidos compartidos. Permisos distintos por fuente; ninguna imagen se publica |

Dentro de la última fuente, las 199 fotos de facturas manuscritas de Bolivia proceden de un solo talonario de un mismo emisor, con números entre 1222 y 1400. Sirven para estudiar escritura a mano, sombras e inclinación, no para medir emisores o formatos nuevos. Su partición original comparte emisor y plantilla entre entrenamiento y prueba. El identificador anotado es el del cliente, viene de un registro externo y en 47 fotos es 0; en una foto revisada no coincide con el papel. En el entrenamiento se usan 40, de números distintos, solo con número, fecha y total. Se compararon con la imagen: en dos el total manuscrito es dudoso. Las anuladas se excluyen.

El texto OCR que acompaña a FATURA no contiene el nombre del emisor, pero las imágenes sí. Se comprobó en las 34 plantillas que lo anotan.

## Resultado

### Primer ensayo: sin conclusión

Duró unas 2 h 40 min. Solo un documento tuvo las dos propuestas y la transcripción, así que ninguna medida se puede evaluar.

| Maestro | Páginas leídas de 96 | Qué pasó | Corrección |
| --- | ---: | --- | --- |
| PaddleOCR-VL-1.8 | 5 | Su configuración trae la caché desactivada: una página de 1.635 tokens tardó 2.493 s | Se activa la caché |
| NuExtract3 | 96, con 45 respuestas útiles | Se pedían números y un `1,385` impreso volvió como `1385`. Las otras 51 páginas agotaron la memoria de la GPU | Los importes se piden como texto impreso. La atención se calcula en `float32`, que en una T4 evita reservar unos 4 GB por página |
| Xiaomi-OCR-0 | 28, con 20 respuestas útiles | Escribe `Issuer` y `Receiver` con mayúscula y el lector no los reconocía. Se agotó el tiempo | El lector acepta mayúsculas |

Con las mismas respuestas, corregir el lector llevó a Xiaomi-OCR-0 de 0 a 17 aciertos de 19 en el nombre del emisor y de 0 a 13 de 17 en su identificador. El error era nuestro, no del modelo.

Los criterios no cambian. El segundo ensayo usa los mismos 96 documentos.

### Segundo ensayo: no cumple

Mismos 96 documentos. NuExtract3 volvió a agotar la memoria porque Kaggle usó una versión anterior del código, así que se repitió solo ese maestro. Las respuestas de Xiaomi-OCR-0 y PaddleOCR-VL-1.8 son las del segundo envío. Hubo 58 documentos con las dos propuestas y la transcripción: NuExtract3 dio 96 respuestas útiles, Xiaomi-OCR-0 61 y PaddleOCR-VL-1.8 91 transcripciones.

| Medida | Meta | Resultado | Cumple |
| --- | --- | ---: | --- |
| Acierto de los campos en que coinciden | Al menos 98 % | 94,9 % (338 de 356) | No |
| Comparación con cada maestro solo | Más que ambos | NuExtract3 87,3 % (2.801 de 3.207), Xiaomi-OCR-0 37,5 % (1.097 de 2.928) | Sí |
| Fotos reales que ganan al menos un campo | Al menos 50 % | 56 % (36 de 64) | Sí |

La coincidencia se mide sobre menos campos, los más fáciles, así que la segunda fila no compara los mismos valores.

En las fotos reales, que son las que se querían completar, el acierto baja a 87,4 % (83 de 95). En los documentos ficticios es 97,7 % (255 de 261).

La tercera medida se cumple, pero dice poco. De los 290 campos ganados en fotos reales, 212 son "no aparece" y 35 son el tipo de documento. Quedan 43 valores impresos, en 21 fotos, y solo una foto ganó datos de sus líneas. Cantidades y precios unitarios, que eran el motivo del ensayo, casi no se obtienen.

Al revisar los 18 desacuerdos con la anotación, algunos son fechas con día y mes intercambiados o nombres de emisor escritos de otra forma. No se descuentan: el criterio se fijó antes y no se comprobó en la imagen quién tiene razón.

**Cambio posterior a los datos.** Tras ver las respuestas del segundo envío se añadieron dos correcciones: el lector repara corchetes mal cerrados, y dos respuestas vacías ya no cuentan como coincidencia en número, fecha, emisor y total. Con ambas a favor, el criterio tampoco se cumple.

**Decisión.** La v0.3 se entrena sin campos de los maestros. La comparación prevista para el artículo, con y sin maestros, no se hace con esta versión. Un nuevo intento necesitaría un segundo maestro más fiable que Xiaomi-OCR-0 y una ficha propia.
