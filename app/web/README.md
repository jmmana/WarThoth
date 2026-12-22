# WarThoth Web

**Especificación propuesta** · [#14](https://github.com/jmmana/WarThoth/issues/14) · [15 componentes](../../docs/COMPONENTS.md) · [Pruebas de aceptación](../../docs/ACCEPTANCE.md) · [Seguridad](../../docs/SECURITY.md)

La aplicación web está pensada para equipos que revisan documentos en un servidor propio. Proponemos TypeScript y WarUI para compartir el visor, los formularios y las tablas con [Desktop](../desktop/README.md). El navegador usa la [API](../../api/README.md). Antes de subir archivos, mostrar servidor, organización y política de retención.

## Pantallas

| Vista | Información y acciones |
| --- | --- |
| Bandeja | Espacio activo, filtros por familia, lote, proveedor, fecha, estado, responsable y motivo de revisión. Ordenar por antigüedad o prioridad. |
| Nueva carga | Seleccionar documentos, perfil automático o explícito, país y salida. Mostrar incompatibilidades, tamaño y destino antes de confirmar. |
| Lote | Contadores por estado, progreso por elemento y causas de fallo. Reintentar los elementos elegibles sin repetir los exitosos. |
| Revisión | Original a la izquierda, cabecera y detalle editable a la derecha. Pestañas para impuestos, totales, validaciones, JSON y evidencia. |
| Historial | Comparar lectura original, correcciones, reglas aplicadas, decisiones, exportaciones y reprocesos. |
| Administración | Miembros, permisos, perfiles publicados, retención y estado de modelos permitidos. Descargar pesos del servidor requiere permiso de operación. |

## Una revisión de principio a fin

1. El operador recibe un lote y asigna un documento pendiente. Mostrar claramente si otro revisor ya lo está trabajando.
2. Seleccionar un campo resalta su región y página. Seleccionar una línea muestra sus impuestos junto al resumen de cabecera. Las advertencias también se comunican por texto y pueden recorrerse con teclado.
3. Si el IVA de dos productos está intercambiado, comparar sus tarifas con el documento. Guardar la asociación corregida y el motivo en una revisión nueva. El Engine vuelve a validar el documento completo.
4. El aprobador compara cambios, acepta la revisión concreta o devuelve el expediente con motivo. Una intervención humana no modifica los pesos. La [autorización para aprendizaje](../../docs/components/CORRECTIONS.md) tiene un flujo independiente.
5. Exportar el perfil y revisión seleccionados, con versión y estado visibles. Los archivos preliminares, si están permitidos, se marcan como borradores y se excluyen de integraciones automáticas.

## Permisos y recuperación

El operador puede cargar y consultar lo asignado. El revisor puede proponer cambios. El aprobador decide. El administrador asigna capacidades y políticas. La política puede exigir revisión y aprobación por personas distintas. La API verifica cada operación y cada objeto, incluida la descarga de imágenes.

Al expirar la sesión, bloquear la vista y solicitar autenticación. Conservar borradores solo en el espacio autorizado. Si otra persona cambió el registro, mostrar diferencias antes de guardar. En equipos compartidos, limpiar la vista y la caché sensible al cerrar sesión. Un fallo de red debe permitir consultar la operación iniciada sin duplicar la carga.

## Aceptación

Probar con teclado, aumento de escala e interfaz en español e inglés. En F2, localizar ambos impuestos, corregir y comparar versiones. Simular dos revisores en conflicto y dos organizaciones. Comprobar que un usuario sin acceso no obtiene miniaturas ni exportaciones. Verificar que una página ausente bloquee la aprobación.
