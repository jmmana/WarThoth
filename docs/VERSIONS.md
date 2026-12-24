# Versiones de WarThoth

[Portada](../README.md) · [Familia de modelos](../model/README.md) · [Resultados](../research/RESULTS.md) · [Plan de entrenamiento](ML-TRAINING.md)

Qué aprende cada versión del modelo, con qué datos y qué falta para la 1.0. Todas las versiones de esta página son del tamaño **0.9B**.

## Qué es un peso

Un modelo es una lista enorme de números. Cada número es un **peso**: dice cuánta importancia dar a una pista.

Un ejemplo simplificado. Para saber si `171.500` es el total de una factura, hay varias pistas:

| Pista | Importancia (peso) |
| --- | ---: |
| Está junto a la palabra "Total" | 0,9 |
| Está abajo a la derecha | 0,6 |
| Está junto a la palabra "Teléfono" | −0,8 |

Con un solo peso mal puesto, el modelo podría tomar el teléfono como total. **Entrenar es corregir esos números**: el modelo lee una factura, se compara su respuesta con la correcta y los pesos se mueven un poco. Se repite miles de veces. En un modelo real nadie asigna las pistas a mano ni se pueden leer una por una: aparecen solas durante el entrenamiento.

## Qué pesos son de WarThoth

WarThoth no se entrena desde cero. Parte de [GLM-OCR](https://huggingface.co/zai-org/GLM-OCR), un modelo abierto que ya sabe leer texto en imágenes, y le enseña a entender facturas. Es un **ajuste fino** con LoRA.

| Parte | Cantidad de pesos | Tamaño en disco | Qué hace |
| --- | ---: | ---: | --- |
| Base GLM-OCR, sin cambios | Unos 1.107 millones | 2,5 GB | Leer texto e imágenes |
| **Adaptador WarThoth, lo que se entrena** | **32 millones, cerca del 3 %** | **123 MB** | Convertir la lectura en el JSON de la factura |

Es como contratar a alguien que ya sabe leer y enseñarle contabilidad. El adaptador no funciona sin la base.

El nombre 0.9B indica la clase de tamaño. El recuento real, con la base completa, es de unos 1.100 millones; el nombre definitivo se decidirá antes de publicar.

## Versiones entrenadas

| | v0.1 | v0.2 | v0.3 |
| --- | --- | --- | --- |
| Estado | Terminada | Terminada | **Terminada el 24 de diciembre de 2026** |
| Qué aprende | Facturas en español con formato colombiano | Un mismo JSON para varios países y fotos reales | Facturas largas, códigos de unidad y país sin declarar |
| Documentos de entrenamiento | 2.317 | 4.185 | 7.764 |
| Ficticios | 2.317 | 2.830 | 5.443 |
| Fotos reales de fuentes públicas | 0 | 1.355 | 2.321 |
| Campos correctos (F1) | 0,917 | 0,863 | **0,974** |
| Líneas correctas (F1) | 0,626 | 0,809 | **0,975** |
| Emisor correcto en facturas reales | 1 de 12 | 20 de 24 | 16 de 24 |
| Metas cumplidas | 3 de 4 | 3 de 6 | 7 de 9 |
| Ficha completa | [001](../research/runs/001-v0.1.md) | [002](../research/runs/002-v0.2.md) | [004](../research/runs/004-v0.3.md) |

La v0.1 y la v0.2 se midieron con documentos distintos, y los de la v0.2 son más variados. Sus cifras no se comparan directamente. Las de la v0.2 y la v0.3 sí: salen de los mismos 80 documentos ficticios. Las facturas reales son otra muestra en cada columna; en la de la v0.3, la v0.2 acierta el emisor en 21 de 24.

F1 resume en un número de 0 a 1 cuántos datos encuentra el modelo y cuántos de los que da son correctos. 1 es perfecto.

**Qué falló en cada una y qué se corrigió**

| Versión | Error encontrado | Qué se hizo |
| --- | --- | --- |
| v0.1 | Confundía a la entidad tributaria impresa en la página con el emisor | La v0.2 aprendió con páginas que imprimen terceros |
| v0.2 | Leía el código de unidad 94 como si fuera la cantidad | La v0.3 aprende con esos códigos |
| v0.2 | Perdía líneas en facturas de varias páginas | La v0.3 incluye facturas de hasta 60 líneas. El motor ya lee dos veces esas facturas |
| v0.2 | No reconocía facturas colombianas si no se decía el país | La v0.3 oculta el país en el 30 % de los ejemplos |
| v0.3 | Vuelve a tomar a la entidad tributaria como emisor en algunas facturas reales | El motor ya las manda a revisión. La v0.4 lo corregirá en el entrenamiento |

La [prueba con modelos maestros](../research/runs/003-teachers.md) no alcanzó su meta, así que la v0.3 no usa sus respuestas.

## Versiones previstas

El contenido puede cambiar según lo que falle en la anterior.

| Versión | Qué tendrá | Cuándo termina |
| --- | --- | --- |
| **v0.4** | Emisor frente a entidad tributaria, retenciones y más diseños | Cuando cumpla las dos metas que la v0.3 no alcanzó |
| **v0.5** | Candidata final: se repite el entrenamiento para comprobar que el resultado no fue suerte y se ajusta cuándo aceptar una factura sin revisión | Cuando ninguna factura aceptada tenga un error crítico en validación |
| **v1.0** | La v0.5 medida con los 770 documentos reservados, que nunca se han usado | Cuando se revisen resultados, licencias y privacidad para publicarla |

Si la v0.5 falla, habrá otra versión antes de la 1.0.

Los otros tamaños, [Nano, 2B y 4B](../model/README.md), tendrán su propia numeración y empezarían después.

## Facturas reales propias

Ninguna factura privada se ha usado para entrenar la v0.1, la v0.2 ni la v0.3. Algunas se usan solo para probar, en máquinas propias, y aquí se publican únicamente recuentos.

La v0.4 podría usar copias anonimizadas, con todos los datos sustituidos por otros ficticios, en una sesión privada de Google Colab. Un modelo puede memorizar datos de sus ejemplos, así que esa versión no se publicará sin comprobarlo antes. [Gobernanza de datos](DATASET-GOVERNANCE.md)
