# Benchmark de WarThoth

**Estado inicial** · [Registro de resultados](../research/RESULTS.md) · [Ficha de ejecución](BENCHMARK-RUN.md) · [Protocolo](../research/README.md) · [Seguimiento](https://github.com/jmmana/WarThoth/issues/23)

## Regla de evidencia

Cada prueba y experimento debe quedar documentado, incluidos pilotos, resultados negativos, errores técnicos, descartes, regresiones y repeticiones. Cada conclusión cuantitativa debe remitir a una ejecución identificable. Una tarea de evaluación se completa cuando se han registrado la prueba, la evidencia y sus limitaciones, cualquiera que sea el resultado.

La documentación completa se guarda en el entorno autorizado para los datos. El registro público solo contiene material cuya divulgación esté permitida. Si una ejecución no admite divulgación, conservarla en el registro interno y excluir sus cifras de las afirmaciones públicas.

## Ciclo de una ejecución

1. **Antes.** Asignar un identificador único. Fijar hipótesis, comparación, partición, campos, tolerancias, criterio de éxito, presupuesto y configuración. Separar exploración, validación y prueba reservada.
2. **Durante.** Conservar manifiesto de casos, referencia, salida original, salida normalizada, decisión, tiempos, memoria y fallos. Documentar transformaciones y componentes auxiliares. Incluir cada intento, también el que falla antes de producir JSON.
3. **Después.** Conciliar el número de casos, explicar exclusiones, tabular los errores, comparar con la referencia y revisar las condiciones de divulgación. Registrar tanto las mejoras como las regresiones.
4. **Al repetir.** Asignar un nuevo identificador y enlazar el original. Conservar el historial. Explicar qué cambió y qué diferencias superan las tolerancias fijadas.
5. **Al publicar.** Vincular README, ficha de modelo y tablas del artículo a la versión exacta de las ejecuciones correspondientes. Validar la reproducción de la parte abierta desde un entorno limpio. Distinguir resultados preliminares, reproducidos y corregidos.

## Unidad y separación de pruebas

La unidad para aceptación es el documento completo. Cada página y cada fila se conservan para diagnóstico. Los grupos de duplicados y todas las representaciones de una misma operación permanecen juntos. Separar los conjuntos de entrenamiento, validación y prueba antes del ajuste. Congelar el umbral de revisión en validación.

Informar por familia, país, idioma, origen real o sintético, emisor y plantilla conocidos o nuevos, calidad, páginas y modalidad. Hacerlo solo donde haya datos adecuados y autorización. El estudio inicial se centra en facturas. Las órdenes, recibos, notas crédito y débito, remisiones y futuras familias requieren sus propias referencias. Mantener separados PDF con texto, imagen, escaneo y XML.

## Fotos reales y documentos deteriorados

Reservar fotos de cámara reales, incluidas capturas sin XML. Separarlas de los escaneos, las páginas renderizadas y los deterioros simulados. Registrar sombras, reflejos, arrugas, inclinación, distorsión de perspectiva, desenfoque y recortes. Definir la intensidad de cada defecto con ejemplos antes de evaluar. Una foto puede tener varios defectos y cuenta una sola vez en el total.

Para simular deterioros, generar variantes **después de separar los documentos** y mantenerlas en la partición del original. Registrar transformación, intensidad y semilla. Comparar cada variante con su original, revisar qué campos siguen legibles y medir errores en esos campos. En los que dejan de leerse, medir por separado abstenciones y valores sin respaldo. Una variante sintética de un documento privado conserva sus restricciones.

Informar cobertura y riesgo crítico por país, idioma, familia, modalidad y calidad. Distinguir las pruebas con y sin XML de referencia, siempre oculto para el modelo visual. Indicar el número de documentos únicos de cada grupo y señalar los grupos sin evidencia. Usar la [ficha de ejecución](BENCHMARK-RUN.md) para registrar las condiciones.

## Métricas mínimas

| Pregunta | Medición y denominador |
| --- | --- |
| ¿Se obtuvo una respuesta aprovechable? | JSON válido y cumplimiento del esquema como dos tasas distintas sobre todos los documentos elegibles. Contar aparte fallos técnicos y tiempo agotado. |
| ¿Son correctos los campos? | Coincidencia exacta y normalizada. Precisión, exhaustividad y F1 por campo y por grupo. Registrar valores inventados, ausencias y errores de evidencia. |
| ¿Se conservaron los productos? | Emparejamiento uno a uno y F1 de filas completas. Sobrantes son falsos positivos y faltantes son falsos negativos. |
| ¿Se asignaron correctamente los impuestos? | Coincidencia de tipo, ámbito, línea, base, tarifa, importe y retención. Registrar por separado conciliación aritmética y fidelidad al documento. |
| ¿Cuánto se automatizó? | Cobertura = aceptados automáticamente / elegibles. Riesgo = aceptados con algún error crítico / aceptados automáticamente. Informar precisión y exhaustividad del envío a revisión frente a la referencia. |
| ¿Qué recursos requirió? | Mediana y p95 por documento y página, páginas por minuto, RAM y VRAM máximas, tiempo de entrenamiento, equipo y tamaño de lote. Informar arranque en frío y ejecución estable por separado. |

En cada tasa, informar numerador y denominador. Un denominador cero se marca como no estimable. Registrar casos sin referencia aparte. La contabilidad debe cumplir **elegibles = aceptados automáticamente + enviados a revisión + fallos técnicos**, con categorías excluyentes. Los documentos excluidos se cuentan y justifican antes de calcular tasas.

## Comparación justa

- Comparar sobre las mismas entradas y el mismo contrato de salida. Para un lector que requiere un extractor posterior, medir ambos componentes y el coste total. Fijar el acceso a texto, cajas y metadatos antes de la prueba.
- Documentar si los modelos comparten base, datos conocidos o docentes. Mantener las etiquetas de prueba independientes de los sistemas evaluados.
- Comparar con la referencia anterior bajo el mismo protocolo. Marcar como no comparable cualquier resultado afectado por cambios de partición, definición o equipo para la métrica en cuestión. Para cambiar el protocolo, ejecutar de nuevo la referencia.
- Incluir incertidumbre de las diferencias por grupos independientes, o la variación por partición cuando falten grupos. Declarar la limitación. Analizar la relación entre revisión, error y coste.
- Los indicadores de terceros se identifican como externos con fuente, versión y tarea. Solo las mediciones propias trazables pueden presentarse como resultados de WarThoth.

## Comparación de variantes

Para cada [variante de WarThoth](../model/README.md), fijar antes de la prueba el caso de uso, la referencia, la mejora mínima y los límites de riesgo, cobertura, memoria y latencia. Usar las mismas entradas, particiones y reglas del Engine. Registrar la base, los parámetros reales, la cuantización y los componentes auxiliares. Si se cambia de arquitectura o de datos, explicar qué cambió y evitar atribuir la diferencia únicamente al tamaño.

El piloto 0.9B establecerá la referencia local. Para Nano, medir todas las alternativas comparadas en la misma CPU. Para 2B, informar el F1 de filas completas en tablas multipágina. Para 4B, comparar errores críticos a igual cobertura, incluidos los impuestos asignados a la línea equivocada. Cuando no se alcance la cobertura acordada, registrar esa limitación. Conservar también los resultados generales para detectar regresiones.

## Material de reproducción

Cada ejecución abierta enlaza su ficha, versión de datos apta para divulgación, entorno, parámetros, instrucciones, desglose de resultados y repetición independiente cuando exista. Las ejecuciones restringidas conservan el detalle en su entorno. Para los materiales abiertos se usarán documentos sintéticos independientes o fuentes con permisos específicos de distribución. La revisión de privacidad incluye metadatos, salidas de notebooks, errores, capturas y ejemplos.
