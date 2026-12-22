# Playground público

**Especificación propuesta** · [#34](https://github.com/jmmana/WarThoth/issues/34) · [15 componentes](../../docs/COMPONENTS.md) · [Pruebas de aceptación](../../docs/ACCEPTANCE.md) · [Seguridad](../../docs/SECURITY.md)

La demostración pública permitirá entender qué entrega WarThoth antes de instalarlo. El primer recorrido usará exclusivamente documentos ficticios creados para esa finalidad. El selector ofrecerá casos precargados. Las personas que necesiten procesar sus archivos se dirigirán a [Desktop](../../app/desktop/README.md) o al servidor de su organización.

## Recorrido en español e inglés

1. Seleccionar factura, orden o recibo. Mostrar modalidad de lectura, país de referencia o perfil de ejemplo y propósito del caso. Explicar cuáles son los datos esperados.
2. Elegir una vista canónica, contable, de compras o evidencia compatible con la familia. Comparar documento y JSON. Al elegir un campo, resaltar su ubicación y explicar el origen del valor.
3. En el caso de impuestos intercambiados, señalar por qué cuadra el total y por qué la asignación de líneas requiere revisión. Corregir una copia temporal y comparar antes y después.
4. Cambiar de perfil sin repetir extracción. Descargar el ejemplo con versión y procedencia o reiniciar la sesión. Enlazar a instalación, documentación y resultados cuando estén disponibles.

## Modos de demostración

| Modo | Qué ve la persona | Restricción |
| --- | --- | --- |
| Ejemplo preparado | Documento ficticio con salida previamente escrita y aviso visible de simulación | Ningún tiempo ni tasa se presenta como rendimiento del modelo. |
| Inferencia real sobre catálogo | Versión concreta, recursos, estado de cola, tiempo observado y salida real | Habilitar solo al disponer de pesos autorizados y capacidad dentro del presupuesto. |
| Capacidad agotada | Aviso, opción de reintentar o elegir una demostración preparada | El cambio de modo debe ser visible y voluntario. |

## Privacidad y operación

Bloquear en el servidor archivos externos, enlaces arbitrarios y parámetros que permitan leer objetos fuera del catálogo. Permitir solo identificadores admitidos. Aislar sesiones, limitar solicitudes y concurrencia y borrar modificaciones temporales al terminar o vencer la sesión. Evitar registrar valores editados y desactivar aprendizaje. Comprobar la licencia y los metadatos de cada recurso público.

## Aceptación

Probar navegación por teclado, contraste, zoom y cambio de idioma. Verificar que dos pestañas de usuarios distintos no compartan correcciones, que no se acepte una carga privada y que el modo se reconozca incluso sin color. Una salida de ejemplo nunca debe entrar en el [registro del benchmark](../../research/RESULTS.md) como medición. Véanse los [escenarios de demostración](../../docs/DEMO.md).
