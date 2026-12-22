# Webhooks y notificaciones

**Especificación propuesta** · [#29](https://github.com/jmmana/WarThoth/issues/29) · [15 componentes](../../docs/COMPONENTS.md) · [Pruebas de aceptación](../../docs/ACCEPTANCE.md) · [Seguridad](../../docs/SECURITY.md)

Las notificaciones internas sirven a operadores y revisores. Los webhooks avisan a integraciones autorizadas. El estado consultable en la [API](../../api/README.md) permite recuperarse de entregas perdidas o desordenadas.

## Catálogo inicial

| Evento | Disparador | Acción esperada |
| --- | --- | --- |
| `job.completed` | Todos los elementos alcanzaron una disposición de procesamiento | Consultar contadores y revisar errores individuales. |
| `result.needs_review` | Una regla detiene la entrega | Mostrar en la bandeja del revisor. |
| `result.approved` | Se registró la aprobación de una revisión concreta | Verificar vigencia y permiso antes de importar al ERP. |
| `result.revised` | Una revisión sustituye a otra | Suspender exportaciones obsoletas y reconciliar destinos que ya consumieron la anterior. |
| `item.failed` | Fallo terminal de un elemento | Abrir diagnóstico seguro y ofrecer reintento autorizado. |
| `model.update_available` | El catálogo autorizado ofrece una versión compatible | Aviso administrativo local cuando se permita consultar actualizaciones. |

## Registro y entrega

1. El administrador elige espacio, eventos, destino HTTPS permitido y responsable. Validar titularidad mediante un evento de prueba ficticio. Evitar destinos arbitrarios y redirecciones fuera de la lista autorizada. Las redes internas se configuran explícitamente.
2. Registrar el cambio y su evento pendiente de forma consistente. El mensaje incluye ID de evento, versión, tipo, hora UTC, referencia opaca de espacio y recurso, revisión y correlación. Excluir factura, nombres, importes, imágenes, tokens y enlaces de descarga directa.
3. Autenticar la entrega con un mecanismo estándar de firma y marca temporal mediante biblioteca mantenida. Identificar la clave para rotación. El receptor comprueba procedencia y vigencia, registra el ID antes de actuar y consulta el recurso con credenciales propias.
4. Asumir entrega al menos una vez. Un reintento conserva el ID del evento y registra un intento nuevo. El receptor deduplica por suscripción e ID y compara la revisión vigente. Una repetición manual tampoco dispara otra extracción.

## Fallos y experiencia de usuario

Una respuesta 2xx confirma recepción. Ante desconexión, 429 o 5xx aplicar espera creciente con límite y respetar el plazo indicado por el receptor. Suspender ante rechazo persistente de credenciales. Registrar intentos agotados para inspección y reenvío autorizado. Configurar tiempo máximo, retroceso, retención y número de intentos antes de habilitar cada destino.

La bandeja de Web y Desktop agrupa alertas por documento y revisión. Permitir marcar como leída y abrir el recurso con permiso vigente. Leer una alerta no aprueba el documento. En local aislado, mantener avisos en la aplicación y bloquear envíos externos.

## Aceptación

Simular una caída del receptor, un duplicado y una aprobación antigua recibida tras una corrección. Debe existir una sola acción por revisión vigente y ninguna exposición de datos en el mensaje. Comprobar revocación, rotación, historial de entregas y reenvío sin alterar resultados.
