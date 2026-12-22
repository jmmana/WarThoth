# CLI y carpetas

**Especificación propuesta** · [#9](https://github.com/jmmana/WarThoth/issues/9) · [15 componentes](../../docs/COMPONENTS.md) · [Pruebas de aceptación](../../docs/ACCEPTANCE.md) · [Seguridad](../../docs/SECURITY.md)

La terminal y el servicio de vigilancia comparten el [Engine](../../engine/README.md). Una instalación local procesa sin servicio HTTP. Un cliente remoto debe indicar el destino y sus permisos antes de transferir archivos.

## Operaciones previstas

| Operación de CLI | Qué recibe y qué entrega |
| --- | --- |
| `extract` | Archivo, familia o modo automático, país, idioma, perfiles y destino. Emitir el resultado a salida estándar o archivo. Separar diagnósticos en la salida de errores. |
| `batch` | Directorio o manifiesto de entradas con identificador y perfil por elemento. Entregar informe de lote con resultados individuales. |
| `watch` | Entrada vigilada, política de estabilidad y destinos. Permitir pausa y cierre ordenado. |
| `status` y `retry` | Consultar una ejecución y reanudar elementos fallidos recuperables. Mantener referencias al intento anterior. |
| `models` y `doctor` | Consultar versiones y recursos locales, verificar instalación y ejecutar un ejemplo ficticio sin revelar rutas privadas ni credenciales. |

Aplicar valores predeterminados, configuración de espacio, configuración de carpeta y opciones explícitas, en ese orden. Las restricciones de seguridad prevalecen. Registrar la configuración efectiva y ocultar secretos. Los nombres son propuestas de interfaz y se validarán antes de publicar comandos.

## Recorrido de un archivo

1. Observar solo la entrada configurada. Excluir temporales, enlaces que salgan del directorio y carpetas de salida. Esperar cierre y estabilidad entre lecturas. Si la copia nunca termina, registrar el motivo.
2. Tomar una reserva exclusiva y persistente. Detectar duplicados por espacio, huella del contenido, intención y revisión de configuración. El mismo nombre con contenido nuevo se procesa por separado. Un reproceso explícito genera otra ejecución.
3. Procesar cada elemento sin mezclar perfiles. Publicar los archivos desde un temporal completo y registrar el resultado antes de archivar el original. Si no se puede mover el original, reanudar el archivado sin repetir la inferencia.
4. Recuperar reservas vencidas tras un corte y reconciliar el registro de trabajos con los archivos publicados. Limitar reintentos de errores transitorios. Los errores permanentes quedan en cuarentena con motivo.

| Carpeta propuesta | Contenido |
| --- | --- |
| `entrada` | Originales pendientes. El usuario controla los permisos. |
| `trabajo` | Reservas y temporales aislados. |
| `salida` | JSON por identificador, revisión y perfil apto para entrega según la política. Evitar nombres sensibles. |
| `revision` | Referencias a casos dudosos y motivos. Separar del consumo automático. |
| `procesados` | Originales archivados según retención y autorización. |
| `errores` | Cuarentena con diagnóstico seguro y acción sugerida. |

## Resultado

El informe incluye identificador de lote, fechas, versión, elementos recibidos, entregados, en revisión, fallidos, cancelados y duplicados. Cada elemento tiene una sola disposición final. Registrar reintentos por separado. Proponemos códigos de salida 0 para lote completo sin pendientes, 2 para revisión sin fallos, 3 para fallos parciales y 4 para imposibilidad de iniciar. La condición más grave prevalece.

## Aceptación

Probar una factura, una orden, un archivo dañado y una copia repetida. Interrumpir la escritura, llenar el disco y reiniciar. Verificar informe conciliado, JSON completo, cuarentena y ausencia de entregas duplicadas. Consultar la [configuración común](../../docs/CONFIGURATION.md).
