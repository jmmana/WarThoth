# UiPath, Excel y Power BI

**Especificación propuesta** · [#31](https://github.com/jmmana/WarThoth/issues/31) · [15 componentes](../../docs/COMPONENTS.md) · [Pruebas de aceptación](../../docs/ACCEPTANCE.md) · [Seguridad](../../docs/SECURITY.md)

La primera integración usará la [API](../../api/README.md) y exportaciones aprobadas. El objetivo es que un robot y un informe vean el mismo importe aunque un documento tenga muchas líneas. Los conectores nativos, si se desarrollan, se identificarán aparte.

## UiPath

1. El robot recoge un archivo estable de una ubicación autorizada. Construye una referencia de negocio opaca y conserva la clave de operación junto al elemento de cola.
2. Usar la actividad [HTTP Request](https://docs.uipath.com/activities/other/latest/developer/http-request) con credenciales gestionadas. Enviar al servicio los perfiles solicitados y guardar el ID devuelto antes de continuar.
3. Consultar con espera limitada o reaccionar a una [notificación](NOTIFICATIONS.md). Ante una desconexión, recuperar el trabajo original. Un problema técnico recuperable vuelve a la cola y una inconsistencia de negocio se deriva a revisión.
4. Antes de registrar en un ERP, consultar la última revisión aprobada y controlar si ya se entregó a ese destino. Conservar acuse externo y referencia de revisión. Si el ERP aceptó pero se perdió la respuesta, conciliar primero y dejar el caso pendiente si no hay confirmación.
5. Si llega una corrección posterior, registrar una excepción de conciliación. El robot no modifica automáticamente una contabilización anterior.

## Excel con Power Query

Partir de una exportación JSON autorizada por documento o de un conjunto aprobado para el mismo espacio. Importar mediante el [conector JSON](https://learn.microsoft.com/en-us/power-query/connectors/json). Preparar consultas separadas por nivel, mantener identificadores y prefijos como texto y definir moneda, cultura y precisión antes de convertir importes. Mostrar errores de conversión sin sustituirlos por cero.

| Tabla | Granularidad y clave | Campos de ejemplo |
| --- | --- | --- |
| Documentos | Una fila por documento y revisión vigente | Familia, moneda, fecha, subtotal, impuesto resumen y total |
| Líneas | Una fila por documento, revisión y número de línea | Código, descripción, cantidad, precio y base |
| Impuestos de línea | Una fila por línea y tributo | Tipo, tarifa, base e importe |
| Impuestos de cabecera | Una fila por documento, revisión y concepto | Ámbito, resumen o cargo, tarifa, importe y retención |
| Incidencias | Una fila por regla y campo | Estado, motivo y fecha de revisión, sin incluir texto confidencial |

Mantener el origen de la factura y la orden de compra diferenciados. Proteger las exportaciones frente a texto interpretado como fórmula. Las tablas de revisión requieren permisos independientes de los informes de negocio.

## Power BI

Crear claves únicas que incluyan espacio, documento y revisión. Definir [relaciones](https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-relationships-understand) de uno a muchos desde documentos a líneas y desde líneas a sus impuestos. Relacionar el resumen de cabecera directamente con documentos. Mantener una ruta inequívoca de filtros. Sumar el total desde Documentos y explicar el detalle desde las otras tablas.

Sincronizar por cursor de cambios y revisión, procesar anulaciones y mantener solo la revisión vigente en la vista principal. Guardar el cursor tras completar la actualización. Separar monedas y estados. Aplicar seguridad por organización en origen y comprobar el acceso del usuario del informe.

## Aceptación

En F1, los dos renglones deben dar un solo documento por 171.500 COP y 21.500 COP de IVA. Dos actualizaciones o notificaciones repetidas conservan la misma cifra. F2 se mantiene pendiente hasta aprobar la corrección. Probar una orden, identificadores con ceros iniciales, dos monedas, una revisión nueva y credenciales vencidas. Registrar versión de cada herramienta y resultado de las pruebas.
