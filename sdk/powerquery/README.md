# Resultados WarThoth en Excel y Power BI

**Estos scripts no se han ejecutado:** se escribieron sin Power Query disponible. Pruébelos con facturas inventadas antes de confiar en una cifra.

Leen la carpeta de salida del Engine (`python -m warthoth_engine folder ENTRADA SALIDA`), incluidas sus subcarpetas, y producen dos tablas:

| Consulta | Una fila por | Clave |
| --- | --- | --- |
| `Invoices` | documento (totales aquí, una sola vez) | `document_id` |
| `Lines` | renglón, sin totales del documento | `document_id` + `line_index` |

`document_id` es la huella del archivo original. Si el mismo contenido aparece en dos resultados, queda el más reciente. Un JSON que no sea un resultado aparece como `unreadable_file`; `batch-report.json` se ignora.

## Instalar las consultas

Cree cuatro consultas en blanco con **exactamente** estos nombres y pegue cada archivo en el Editor avanzado: `CarpetaResultados`, `ResultadosWarThoth`, `Invoices`, `Lines`. Luego cambie `CarpetaResultados` por su ruta.

- **Excel:** Datos > Obtener datos > De otras fuentes > Consulta en blanco. Cargue `Invoices` y `Lines` como tablas (agréguelas al modelo de datos para relacionarlas) y deje las otras dos como "Solo conexión".
- **Power BI:** Inicio > Transformar datos > Nuevo origen > Consulta en blanco. Desactive "Habilitar carga" en `ResultadosWarThoth`. En la vista de modelo, relacione `Invoices[document_id]` (uno) con `Lines[document_id]` (varios).

## Cuidados

- Sume `total` solo desde `Invoices`, separado por `currency`, y decida qué hacer con `decision` distinta de `accepted`.
- Los importes usan decimal fijo (4 decimales); una cifra con más decimales se redondea. `quantity` es número decimal. Excel guarda los números en coma flotante.
- No incluye impuestos por renglón ni de cabecera como tablas, ni los campos propios del país (`country_fields`).
- Los resultados y el libro contienen datos de facturas: guárdelos como tales y no los publique.
