# Contrato de la App local, versión 0.1

Primera versión de la App: **un usuario, un equipo, sin red externa**. El servidor (`api/`) guarda documentos y revisiones, llama al [Engine](../engine/README.md) y entrega la interfaz (`app/web/`). La interfaz solo usa estas rutas y nunca extrae ni valida por su cuenta.

Quedan fuera de esta versión: organizaciones, permisos por rol, instaladores de escritorio, coordenadas de evidencia, confianza y órdenes de compra.

## Sesión

- El servidor escucha solo en `127.0.0.1`. Al arrancar imprime `http://127.0.0.1:PUERTO/start#CODIGO`, con un código de un solo uso.
- La interfaz envía `POST /v1/session` con `{"code"}`. La respuesta crea la cookie `warthoth_session` (`HttpOnly`, `SameSite=Strict`) y devuelve 204. `DELETE /v1/session` la cierra.
- También sirve `Authorization: Bearer` con el token local. Sin sesión, toda ruta `/v1` responde 401.
- Toda escritura con cookie exige la cabecera `X-WarThoth-Request: 1` y, si llega `Origin`, que sea el propio servidor.

## Recursos

Los errores tienen la forma `{"error": {"code", "message"}}`, sin contenido de documentos. Fechas en ISO 8601 UTC.

| Ruta | Uso |
| --- | --- |
| `GET /v1/health` | `{status, engine_version, reader: {is_available, name}}` |
| `POST /v1/documents` | Multipart, un campo `file` (PDF, PNG, JPG, XML o ZIP de la DIAN). 202 con `DocumentSummary`. Mismo contenido: 200 con el existente y `is_duplicate: true` |
| `GET /v1/documents?status=&search=&cursor=&limit=` | `{items: DocumentSummary[], next_cursor, counts: {status: n}}`, lo más nuevo primero |
| `GET /v1/documents/{id}` | `DocumentDetail` |
| `GET /v1/documents/{id}/pages/{n}` | Imagen PNG de la página, desde 1. Un XML no tiene páginas; un ZIP de la DIAN tiene las de su PDF |
| `POST /v1/documents/{id}/retry` | Repite un documento fallido. 202 |
| `POST /v1/documents/{id}/revisions` | `{expected_revision, document, reason}`. 201 con `DocumentDetail`. 409 `revision_conflict` si cambió |
| `POST /v1/documents/{id}/decisions` | `{expected_revision, decision: "approved" \| "returned", reason?}`. 422 `has_blocking_reasons` si hay errores de contrato o faltan datos esenciales. Un aviso aritmético se puede aprobar solo con `reason` |
| `DELETE /v1/documents/{id}` | Borra la copia de la App y sus revisiones, nunca el archivo del usuario. 204 |
| `GET /v1/documents/{id}/export` | JSON de la última revisión aprobada, en el [formato de factura 1.0](../schemas/invoice/README.md). 409 `not_approved` si no hay |
| `GET /v1/export?format=csv` | Una fila por documento aprobado. Celdas protegidas contra fórmulas |

## Formas

```ts
type Status = "queued" | "processing" | "accepted" | "needs_review" | "failed" | "approved" | "returned";
type Reason = { code: string; path?: string; detail?: string; expected?: string; observed?: string };
type DocumentSummary = {
  id: string; file_name: string; source: "xml" | "pages" | null; status: Status; page_count: number;
  created_at: string; updated_at: string; revision: number; reason_count: number;
  issuer_name: string | null; number: string | null; issue_date: string | null;
  currency: string | null; grand_total: string | null; is_duplicate?: boolean;
};
type Revision = {
  number: number; author: "engine" | "user"; created_at: string; reason: string | null;
  document: InvoiceExtraction; checks: object; reasons: Reason[];
};
type Decision = { revision: number; decision: "approved" | "returned"; reason: string | null; created_at: string };
type DocumentDetail = DocumentSummary & {
  failure: { stage: string; code: string; message: string } | null;
  revisions: Revision[]; decisions: Decision[]; metadata: object;
};
```

`InvoiceExtraction` es el [contrato de extracción 0.1](../schemas/invoice-extraction/README.md). La revisión 1 es la lectura del Engine y no se modifica nunca. Cada corrección crea otra revisión, que el Engine vuelve a validar. Una revisión nueva anula la aprobación anterior. `accepted` significa que pasaron las comprobaciones automáticas, no que una persona lo aprobó.

## ZIP de la DIAN

Un ZIP trae un XML de factura y normalmente su PDF. Los datos salen del XML (`source: "xml"`) y el PDF solo se muestra: `page_count` cuenta sus páginas. Todo se lee en memoria, con los límites del Engine; nada se extrae a una ruta tomada del ZIP. Un ZIP rechazado queda `failed` sin páginas; un PDF ilegible deja el documento sin imagen. Con varios PDF se muestran todos y todas las revisiones llevan el aviso `several_pdfs`; si juntos superan el límite de páginas no se muestra ninguna.

`DocumentDetail.metadata` puede traer, además de la identidad de la lectura:

| Campo | Contenido |
| --- | --- |
| `cufe` | CUFE o CUDE leído del XML (también en un XML suelto). La interfaz lo muestra y no permite editarlo |
| `country`, `country_values` | País detectado y valores propios de ese país; salen en `country_fields` al exportar |
| `container` | `"zip"` cuando el archivo era un ZIP |
| `pdf_name` | Nombre del PDF, si el ZIP trae exactamente uno; si no, `null` |

La interfaz muestra el modelo en uso con `reader.name` de `GET /v1/health`, o «sin modelo: solo XML».
