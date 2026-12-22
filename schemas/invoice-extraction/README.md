# Invoice extraction contract v0.1

**Status: draft for the first pilot.** [Schema](v0.1.json) · [F1](examples/f1-two-rates.json) · [F2](examples/f2-swapped-line-taxes.json) · [Canonical model](../../docs/DOCUMENT-MODEL.md)

This is what a model returns after reading the visible pages of one invoice, credit note or debit note. The Engine turns it into the canonical document and adds evidence, calculated totals and validation. It is not a DIAN or SAT schema.

| Rule | Meaning |
| --- | --- |
| Read, never calculate | Return only what is printed. A missing total stays `null`. |
| Decimals | Strings with a point and no thousands separator. `171.500,00` on the page becomes `"171500.00"`. |
| Missing values | `null`. `field_states` gives the reason by JSON Pointer (`"/header/due_date": "unreadable"`). Without an entry the field is `absent`. |
| `taxable_base` | Line amount after discount and before taxes. |
| `line_total` | Line amount as printed, including its taxes. `null` when the page prints only the amount before taxes. |
| `discount` | Discount amount in currency, never a percentage. |
| `lines[].taxes` | Only taxes printed on that line. |
| `header_taxes` | Taxes and withholdings printed for the whole document. A summary of line taxes is not an extra charge. |
| `rate` | Percentage as printed: `"19"` for 19 %, `"0.4"` for 0.4 %. |
| `grand_total` | Total of the document before withholdings, unless only the net payable is printed. |
| `printed_line_number` | Only when the page prints it. |

**Critical fields:** `header.number`, `header.currency`, `issuer.tax_id`, `receiver.tax_id`, `totals.subtotal`, `totals.tax_total`, `totals.withholding_total`, `totals.grand_total`, `header_taxes`, and per line `quantity`, `unit_price`, `taxable_base` and `taxes`. One wrong critical field makes an accepted document a critical error.

F1 is correct. F2 swaps the line taxes while the document total still balances, so it must go to review.
