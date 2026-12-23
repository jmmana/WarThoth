# Clientes de la API local de WarThoth

Para que otro programa envíe una factura al Engine de este equipo y reciba el JSON. Cubren lo que existe hoy: `GET /v1/health` y `POST /v1/extractions`. **Nada está publicado en PyPI, npm ni NuGet.**

| Carpeta | Uso |
| --- | --- |
| [python](python) | `check_health()`, `extract_document(ruta)`, `read_decimal(texto)`; Python 3.10+, sin dependencias |
| [javascript](javascript) | `checkHealth()`, `extractDocument(ruta)`; Node 20.3+, sin dependencias, con tipos TypeScript |
| [dotnet](dotnet) | `CheckHealthAsync()`, `ExtractDocumentAsync(ruta)`, `ReadDecimal()`; .NET 9+, sin dependencias |
| [powerquery](powerquery) | Tablas de facturas y renglones para Excel y Power BI |
| [uipath](uipath) | La misma llamada con HTTP Request |

```python
from warthoth_client import check_health, extract_document  # pip install -e sdk/python
resultado = extract_document("factura.xml", country="CO")  # país opcional
print(resultado["decision"], resultado["invoice"]["totals"]["total"])
```

```js
import { extractDocument } from "warthoth-client"; // npm install ./sdk/javascript
const result = await extractDocument("factura.xml", { country: "CO" });
```

```csharp
using var client = new WarThothClient(); // referencia a sdk/dotnet/src/WarThoth.Client
var result = await client.ExtractDocumentAsync("factura.xml", "CO");
```

## Reglas comunes

- `invoice` siempre tiene el [mismo formato](../schemas/invoice/README.md), sea cual sea el país.
- Destino fijo `127.0.0.1` (puerto 8765 por defecto), sin proxy ni redirecciones: la factura no sale del equipo.
- Token por parámetro o desde `~/.warthoth/api-token`.
- Los importes son texto decimal; nunca coma flotante.
- Errores tipados: 4xx (petición rechazada), 503 (servicio no disponible), plazo agotado y el resto (base). Llevan código, estado HTTP, etapa y `Retry-After`.
- El POST no se reintenta solo.
- Sin lotes, trabajos, revisiones ni interfaz asíncrona en Python: la API aún no los ofrece o quedan pendientes.

## Pruebas

Los tres clientes pasan los mismos casos de [vectors/cases.json](vectors/cases.json) (se regeneran con `vectors/build_cases.py`) contra un servidor falso. Requieren `python3`.

```sh
(cd sdk/python && python3 -m unittest discover -s tests)
(cd sdk/javascript && node --test)
(cd sdk/dotnet && dotnet run --project tests/WarThoth.Client.Tests)
```
