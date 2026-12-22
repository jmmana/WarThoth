# Pruebas de aceptación del producto

[Componentes](COMPONENTS.md) · [Estados](ARCHITECTURE.md) · [Benchmark](BENCHMARK.md) · [Ficha experimental](BENCHMARK-RUN.md)

**Plan de pruebas sin ejecutar.** Los siguientes casos son ficticios. Se usarán para probar integraciones y reglas deterministas. Para medir precisión del modelo se necesitan documentos reservados independientes y el protocolo del benchmark.

## F1 · Factura con dos tarifas

Preparar un PDF ficticio y una foto del mismo documento. Usar número F-00017, moneda COP, emisor Proveedor Ejemplo y comprador Cliente Ejemplo. Sin descuentos, cargos ni retenciones. Para esta prueba, comparar en pesos enteros sin tolerancia. Los importes de la tabla usan punto de miles.

| Línea | Cantidad | Precio unitario | Base | Tarifa de ejemplo | IVA | Total de línea |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 2 | 50.000 | 100.000 | 19 % | 19.000 | 119.000 |
| B | 1 | 50.000 | 50.000 | 5 % | 2.500 | 52.500 |
| **Cabecera** | | | **150.000** | | **21.500** | **171.500** |

El resumen representa los mismos impuestos de las líneas. Esperar dos filas y un total de 171.500 COP en el canónico, la vista contable y los informes. Conservar número como texto, importe leído, valor calculado, evidencia y versión. Para probar la revisión, activar una política de aprobación humana antes del ERP. El éxito de validación por sí solo no autoriza el envío.

## F2 · Total correcto con impuestos mal asignados

Conservar el original de F1. Para probar el validador, simular una respuesta del extractor que asigna 2.500 de IVA a A y 19.000 a B. Mantener las tarifas y las bases originales. La suma sigue dando 21.500. La comprobación por fila debe producir `needs_review` y bloquear la entrega automática.

1. Abrir la advertencia y localizar ambas filas en la imagen desde Web o Desktop.
2. Corregir la relación y guardar el motivo. Comprobar que el original sigue disponible y la nueva revisión pasa la comprobación.
3. Aprobar la revisión nueva con identidad autorizada. Entregar una sola vez. Una decisión sobre la versión anterior debe rechazarse.
4. Mantener desactivado el uso de correcciones para entrenamiento. Verificar que el conjunto de entrenamiento permanece sin cambios.

## O1 · Orden de compra y lote mixto

Crear OC-00008 con dos unidades de A a 50.000 COP, comprador y proveedor visibles, fecha solicitada y lugar de entrega. Comprobar cantidad solicitada, total de 100.000 COP y perfil de compra. No inventar impuestos ni exigir identificadores exclusivos de factura.

Procesar F1, O1, un PDF dañado y una copia de F1 en una ventana de deduplicación con la misma configuración. Tras aprobar los dos documentos válidos se esperan cuatro entradas, dos entregas distintas, un fallo en cuarentena y un duplicado enlazado. Repetir con interrupción tras persistir un resultado y antes de archivar el original.

## Pruebas transversales

| Caso | Preparación y acción | Evidencia esperada |
| --- | --- | --- |
| A1 · Escritorio aislado | Instalar en Windows, macOS y Linux limpios. Importar pesos válidos, bloquear red y procesar F1. | Registro por sistema y arquitectura, sin instalaciones manuales de Python, Docker u Ollama. Cero conexiones salientes en modo aislado. |
| A2 · Descarga y retorno | Interrumpir descarga, reanudar, probar archivo alterado y actualizar durante un lote. | Verificación fallida aislada. Trabajo original mantiene revisión. Versión anterior recuperable. |
| A3 · API y SDK | Repetir solicitud con la misma clave y luego cambiar contenido. Comparar REST, Python, .NET y JavaScript. | Una ejecución, conflicto al cambiar contenido y valores equivalentes. |
| A4 · Revisión concurrente | Dos usuarios editan F2 en la misma versión. Intentar acceder desde otro espacio. | Conflicto explícito, sin pérdida de cambios ni acceso a archivo, evidencia o estado ajeno. |
| A5 · Eventos y analítica | Repetir una entrega y enviar una aprobación obsoleta. Actualizar UiPath, Excel y Power BI. | Una entrega válida, un documento y dos líneas en F1. Total sin duplicación. |
| A6 · Agente y perfiles | Solicitar solo el total vía MCP. Proyectar dos perfiles y probar un campo inexistente. | Permisos respetados, una extracción, ausencia explícita y ningún efecto empresarial automático. |
| A7 · Operación | Interrumpir trabajador y restaurar una copia en red aislada. | Elementos reconciliados, sin pérdidas silenciosas ni reapertura de datos eliminados. |
| A8 · Privacidad | Corregir sin consentimiento adicional. En el Playground intentar cargar un archivo propio. | Sin muestra de aprendizaje, sin aceptar archivos privados en el catálogo público y sin datos de sesión compartidos. |
| A9 · Distribución | Instalar cada artefacto desde entorno limpio y repetir con versiones incompatibles. | Matriz por canal y entorno con éxito verificable o error previo a la ejecución y guía de retorno. |

## Registro obligatorio por intento

Conservar identificador, fecha, responsable, commit, configuración, origen permitido, plataforma, versiones, pasos, resultado esperado, observación, estado, evidencia autorizada, incidencias y enlace a la repetición. Clasificar cada intento como pendiente, aprobado, fallido, bloqueado u omitido con motivo. Cuando se mida el modelo, añadir la ficha del benchmark. Publicar únicamente material autorizado.
