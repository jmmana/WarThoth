# Invoice format v1.0

The one JSON WarThoth returns for an invoice, credit note or debit note of any country. [Schema](v1.0.json) · [Colombia](examples/colombia.json) · [Unknown country](examples/unknown-country.json)

| Rule | Meaning |
| --- | --- |
| Same shape always | Every common field is present in every country. |
| `null` | The value is not printed or was not read. It is never invented. |
| `country` | Two-letter code sent with the invoice, or detected from it. `null` when unknown; the common part still works. |
| `country_fields` | Only what one country uses. Empty when the country is unknown or not registered. |
| Amounts | Decimal strings with a point: `"171500.00"`. |
| Tax `type` | `vat`, `consumption`, `withholding` or `other`. `name` is the local name (`IVA`), or `null` when unknown. |
| `taxes` | Taxes of the whole document. They may repeat the line taxes, so do not add both. |

| Country | `country_fields` |
| --- | --- |
| CO invoice | `cufe`, `dian_resolution` |
| CO credit or debit note | `cude` |

To add a country, add its fields to `model/src/warthoth_lab/standard/list_country_fields.py` and test them with example invoices.

Today the country fields come only from the electronic XML. Reading them from a PDF or photo needs the next model, trained with this format.
