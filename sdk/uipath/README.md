# UiPath con la actividad HTTP Request

**Guía sin probar en UiPath Studio.** Es la misma llamada que hacen los clientes de `sdk/`. El robot debe correr en el equipo donde corre el Engine: la API solo escucha en `127.0.0.1`.

1. Arranque el Engine: `python -m warthoth_engine serve` (con `--model NOMBRE` para PDF e imágenes; sin modelo solo lee XML).
2. Guarde el contenido de `~/.warthoth/api-token` (del usuario que arranca el Engine) como credencial segura. No lo escriba en el flujo ni en los registros.
3. Opcional: compruebe `GET http://127.0.0.1:8765/v1/health` antes de empezar.
4. Configure **HTTP Request**:

| Propiedad | Valor |
| --- | --- |
| Method | `POST` |
| Request URL | `http://127.0.0.1:8765/v1/extractions` |
| Header | `Authorization` = `Bearer ` + token (un espacio) |
| Body | multipart/form-data con **un solo** adjunto en el campo `file` y, si se conoce, el campo de texto `country` (`CO`) |
| Timeout | 300000 ms (un modelo en CPU puede tardar) |
| Reintentos | 0: no repita el POST automáticamente |
| Redirecciones y proxy | desactivados |

El nombre del campo del adjunto y las opciones de reintento cambian según la versión del paquete: verifíquelos en la suya.

## Respuesta

| Estado | Significado | Qué hacer |
| --- | --- | --- |
| 200 `decision = accepted` | Pasó las comprobaciones | Seguir |
| 200 `decision = needs_review` (o cualquier otro valor) | Revisar; ver `reasons` | Enviar a revisión humana |
| 4xx | Token o archivo no válido; `error.code` | Excepción de negocio, no reintentar |
| 503 `busy` | Cola llena; encabezado `Retry-After` | Devolver a la cola y esperar |
| 503 `no_reader` | No hay modelo | Avisar; no reintentar |
| Sin respuesta a tiempo | El Engine puede seguir trabajando | Revisar antes de volver a enviar |

## Importes

Vienen como texto (`"119000.00"`) en `invoice.totals` y `invoice.lines`. Conviértalos con `Decimal.Parse(valor, System.Globalization.CultureInfo.InvariantCulture)`, nunca con `Double`. Un `null` significa que no se leyó: no lo cambie por cero. Deje el número de factura y los NIT como `String` para conservar ceros iniciales.
