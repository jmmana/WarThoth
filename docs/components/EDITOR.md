# Editor visual de JSON

**Especificación propuesta** · [#32](https://github.com/jmmana/WarThoth/issues/32) · [15 componentes](../../docs/COMPONENTS.md) · [Pruebas de aceptación](../../docs/ACCEPTANCE.md) · [Seguridad](../../docs/SECURITY.md)

El editor permitirá adaptar el [documento canónico](../../docs/DOCUMENT-MODEL.md) al JSON que espera una empresa. Una transformación puede renombrar, seleccionar, agrupar o calcular campos con reglas controladas. Las preguntas que exijan leer información nueva del original se registran como necesidades de extracción.

## Experiencia de diseño

1. Crear un borrador desde una familia y versión conocidas, duplicar un perfil o importar una definición permitida. Indicar propósito, país, idioma, espacio y responsable.
2. A la izquierda mostrar el documento y el árbol de campos disponibles con tipo, cardinalidad, evidencia y estado. En el centro construir objetos, listas y campos de destino. A la derecha previsualizar JSON y errores con datos ficticios o un resultado autorizado.
3. Asignar origen, nombre, tipo, obligatoriedad, formato, escala y tratamiento de ausencias. Permitir conversiones controladas, redondeo por moneda, agregación y reglas condicionales acotadas. No ejecutar expresiones arbitrarias ni resolver referencias externas no autorizadas.
4. Validar contra el esquema de destino y las reglas de negocio. Señalar rutas duplicadas, ciclos, campos obligatorios sin fuente, cardinalidades incompatibles y pérdidas de precisión. Resaltar el campo junto a la causa.
5. Comparar la versión anterior con el borrador en una colección de prueba. Publicar con permiso específico. Una modificación incompatible crea versión mayor y requiere migración explícita de consumidores.

## Ejemplo ficticio de integración contable

| Fuente conceptual | Destino ilustrativo | Regla |
| --- | --- | --- |
| Número de la factura | `factura.numero` | Texto exacto, conservar ceros iniciales. |
| Identificación del emisor | `proveedor.id` | Mantener tipo y país cuando proceda. |
| Cantidad de cada línea | `partidas[].cantidad` | Una salida por fila de origen, sin mezclar referencias. |
| Tributos de una línea | `partidas[].impuestos[]` | Conservar relación, tarifa, base e importe de esa línea. |
| Resumen por tributo | `resumen.impuestos[]` | Usar el resumen identificado en cabecera y reconciliar con las filas. |
| Total leído | `pago.totalDocumento` | Conservar el documento como fuente. El importe calculado se expone aparte. |

En un campo opcional se puede omitir la clave o producir un nulo con motivo según contrato. Una ausencia crítica genera revisión. Distinguir ilegible, ausente, no aplicable, no soportado y derivado. Mantener evidencia y fórmula de cualquier cálculo. Para un impuesto no visible, evitar inferir automáticamente una tarifa por país.

## Publicar y volver atrás

Conservar identificador, versión del perfil y del canónico, reglas, autor, aprobador, fecha y pruebas. Exportar la definición sin valores del cliente. Validar importaciones contra un dialecto de [JSON Schema](https://json-schema.org/draft/2020-12) acordado y un conjunto limitado de transformaciones. Los trabajos fijan versión al comenzar. Volver a una versión previa afecta solo trabajos nuevos o proyecciones explícitas.

## Aceptación

Producir desde F1 una vista contable y otra de evidencia con una sola extracción. Cambiar un nombre opcional y luego eliminar una propiedad obligatoria. El segundo cambio debe bloquear la actualización silenciosa. Comprobar que una orden de compra no usa reglas exclusivas de factura y que el historial permite reconstruir la salida publicada.
