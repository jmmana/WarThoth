# API REST

**Especificación propuesta** · [#5](https://github.com/jmmana/WarThoth/issues/5) · [15 componentes](../docs/COMPONENTS.md) · [Pruebas de aceptación](../docs/ACCEPTANCE.md) · [Seguridad](../docs/SECURITY.md)

## Qué funciona hoy

El servidor local de la App, según [el contrato 0.1](../app/CONTRACT.md) (un usuario, un equipo, solo `127.0.0.1`). La especificación de abajo sigue siendo una propuesta.

```sh
cd api
uv venv .venv && VIRTUAL_ENV=$PWD/.venv uv pip install -e ../model -e ../engine -e '.[dev]'
.venv/bin/python -m warthoth_api                       # puerto 8766, datos en ~/.warthoth/app, solo lee XML
.venv/bin/python -m warthoth_api --replay respuesta.json   # respuesta guardada en lugar de un modelo
.venv/bin/python -m pytest
```

Al arrancar imprime `http://127.0.0.1:PUERTO/start#CODIGO`. Acepta `--port`, `--data-dir`, `--web-dir` (por defecto `../app/web/dist`) y las opciones de lector y límites del Engine. El token para `Authorization: Bearer` queda en `<data-dir>/api-token`.

- Cola con un solo lector, que se reanuda al reiniciar; revisiones, decisiones, borrado, exportación JSON y CSV.
- Aprobar exige que no haya errores de contrato ni faltantes esenciales; cualquier otro aviso exige un motivo.
- El JSON exportado es la extracción aprobada. Solo existe mientras el estado sea `approved`.

Límites conocidos:

- El código de inicio sirve una vez: tras cerrar la sesión hay que reiniciar el servidor.
- Los datos no van cifrados; los protegen los permisos 700/600. En Windows no se aplican ni el bloqueo del directorio ni esos permisos.
- La política CSP permite atributos `style` (los usa WarUI) y bloquea elementos `<style>` sin archivo; en Chromium, la bandeja y el visor construidos cargaron sin avisos de consola.
- Las páginas se dibujan dos veces (Engine y visor). No se ha probado aquí con un modelo real.

## Especificación

La API propuesta, con FastAPI como opción inicial, expondrá el [Engine](../engine/README.md) a Web, robots y clientes. Las rutas son decisiones de diseño para la versión 1. Antes de implementarlas se publicará un contrato [OpenAPI](https://spec.openapis.org/oas/latest.html) con ejemplos ficticios, límites, permisos y errores por operación.

## Recursos previstos

| Método y ruta | Solicitud y permiso | Respuesta esperada |
| --- | --- | --- |
| GET /v1/health y /v1/version | Sonda de servicio o cliente autorizado | Salud mínima y versiones compatibles. El detalle de infraestructura queda restringido. |
| GET /v1/profiles | Lectura de catálogo | Familias, países, versiones y combinaciones admitidas en el espacio. |
| POST /v1/extractions | Un archivo y opciones. Permiso de procesamiento. | 200 con resultado de validación o revisión. Si el trabajo ya aceptado excede la espera, 202 con referencia al mismo trabajo. |
| POST /v1/jobs | Uno o varios archivos con identificador de cliente por elemento y opciones comunes o individuales | 202, identificador de lote, identificadores de elementos y ubicación de consulta. |
| GET /v1/jobs/{jobId} | Lectura del trabajo propio o delegado | Estado, contadores, motivos y página de resultados individuales. |
| POST /v1/jobs/{jobId}/cancel | Propietario u operador autorizado | Solicitud de cancelación de elementos pendientes. Conservar resultados terminados. |
| GET /v1/results/{resultId} | Lectura de resultado, perfil y revisión permitidos | Documento y validaciones. Una vista adicional compatible reutiliza el canónico. |
| GET /v1/results/{resultId}/evidence | Permiso adicional de evidencia, campo y página | Fragmento o coordenadas autorizados. Evitar entregar el original completo por defecto. |
| POST /v1/results/{resultId}/revisions | Revisor con versión esperada, cambios y motivos | 201 con revisión nueva y validación actualizada. |
| POST /v1/results/{resultId}/decisions | Aprobador con revisión exacta y decisión | Aprobación o devolución con motivo. Bloquear si quedan errores críticos. |
| GET /v1/results | Consulta por espacio, estado, fecha de cambio y cursor | Vista paginada de revisiones para sincronización autorizada. |
| DELETE /v1/results/{resultId} | Permiso de eliminación y política de conservación | 202 con seguimiento del borrado o conflicto motivado por retención. |

## Recorrido de un cliente

1. Consultar perfiles y límites efectivos. La carga multipart incluye archivo, identificador del elemento, familia o modo automático, país, idioma y perfiles con versión. Rechazar rutas de servidor y enlaces remotos como sustituto del archivo.
2. Autenticar la identidad del cliente. Resolver el espacio y permisos en el servidor. Separar lectura, procesamiento, revisión, aprobación, evidencias y administración. Usar TLS en red y credenciales revocables. Los clientes web reciben sesiones de usuario.
3. Enviar `Idempotency-Key` para cada operación con efecto. Dentro del plazo anunciado, la misma identidad, espacio, operación, clave y contenido normalizado devuelven la referencia original. Reutilizar la clave con contenido distinto produce 409. Tras una desconexión consultar el trabajo conocido antes de reintentar.
4. Para 202 seguir `Location` y respetar `Retry-After` o esperar un [webhook](../docs/components/NOTIFICATIONS.md). Un lote puede terminar con elementos fallidos. Consultar cada elemento antes de entregar datos.
5. Leer `request_id`, `job_id`, `item_id`, `result_id`, revisión, estado, versión del modelo, perfil, esquema, advertencias y validación donde correspondan. Una respuesta 200 de transporte puede contener `needs_review`. La exportación empresarial exige la revisión autorizada por la política del destino.
6. Para corregir, enviar la revisión leída como precondición. Si cambió, recargar y comparar. El servidor registra autor, instante y motivos. Una nueva revisión invalida la habilitación anterior para nuevas exportaciones.

## Errores y límites

Cada error devuelve código estable, etapa, mensaje seguro, identificador de solicitud, elemento o campo cuando proceda y señal de reintento. Las respuestas omiten contenido y rutas sensibles.

| HTTP | Causa y acción |
| --- | --- |
| 400, 413, 415, 422 | Solicitud inválida, límite de bytes o páginas, formato o perfil incompatible. Corregir la entrada. |
| 401, 403, 404 | Autenticación, permiso insuficiente o recurso inexistente. Evitar revelar recursos de otros espacios. |
| 409, 412 | Clave en conflicto, retención o precondición de revisión incumplida. Resolver antes de escribir. |
| 429, 503 | Cuota o capacidad temporal. Reintentar con espera acotada y la clave original. |
| 5xx o desconexión | Consultar el estado conocido. Registrar el identificador de solicitud y evitar reenvíos ciegos. |

Antes de la beta definir y publicar por despliegue bytes, páginas, píxeles, elementos por lote, concurrencia, cuotas, tiempo de espera, duración de claves y retención de resultados. Cambios incompatibles requieren nueva versión y guía de migración.

## Aceptación

Enviar F1 dos veces con la misma clave y recuperar un solo trabajo. Cambiar el contenido y esperar 409. En un lote mixto conservar el resultado válido y el error individual. Verificar conflicto entre revisores, aislamiento entre organizaciones, acceso a evidencia y equivalencia con los [SDK](../docs/components/SDK.md).
