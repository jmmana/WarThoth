# WarThoth Demonstration Plan

Use the [public playground](components/PLAYGROUND.md) for catalog-only fictional examples. Local demos may use the upload flow with safe test documents. Walk through [F1, F2 and O1](ACCEPTANCE.md) and label simulated and measured outputs separately.

## Scenario 1 — Invoice

Upload an invoice, detect the family, show supplier and customer, display header and detail lines, separate line and header taxes, reconcile totals and export invoice JSON.

## Scenario 2 — Purchase order

Upload a purchase order, classify it separately from an invoice, extract buyer, supplier, requested lines, delivery date, terms and order total, then export purchase-order JSON.

## Scenario 3 — Multiple profiles

Process one invoice and show canonical JSON, invoice JSON, accounting JSON, country-oriented JSON and evidence JSON.

## Scenario 4 — Human review

Use a low-confidence or inconsistent document. Highlight the source box, show the validation warning, allow correction and record the approved result separately from the model result.

## Demo requirements

- use fictional catalog entries only on the public playground and disable visitor uploads.
- no cloud API key required for the local path;
- model version, schema version and profile visible;
- extracted, validated and approved states clearly distinguished.