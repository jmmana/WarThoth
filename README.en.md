<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/logo-dark.svg">
  <img alt="WarThoth" src="docs/assets/logo-light.svg" width="420">
</picture>

### The open-source document intelligence engine for business automation.

Turn invoices, purchase orders, receipts and operational documents into validated, traceable JSON.

<p>
  <strong>English</strong> · <a href="README.md">Español</a>
</p>

</div>

## What is WarThoth?

WarThoth is an open-source document intelligence platform created by WarlockCode. It is inspired by Thoth, the Egyptian god of writing, knowledge and records.

WarThoth reads business documents and transforms them into reliable JSON structures for accounting, procurement, RPA, ERP, Excel, Power BI and custom applications.

It is a complete product made of:

- **WarThoth Engine:** ingestion, OCR, classification, extraction, normalization and validation.
- **WarThoth API:** REST integration for ERP, RPA and applications.
- **WarThoth App:** visual human-review workspace.
- **WarThoth Model:** specialized models trained and evaluated in Kaggle.
- **WarThoth Schemas:** versioned JSON contracts for document families and profiles.

## Supported document families

| Family | Main purpose | Main data |
| --- | --- | --- |
| **Invoice** | Payables, accounting and tax workflows | Header, lines, taxes, totals and payment |
| **Purchase order** | Procurement and supply | Buyer, supplier, requested lines, delivery and terms |
| **Receipt** | Expense and payment capture | Merchant, items, payment and paid total |
| **Credit note** | Returns and adjustments | Referenced document, reason and adjusted values |
| **Debit note** | Additional charges | Referenced document, reason and added values |
| **Delivery note** | Inventory and receiving | Destination, delivered and pending quantities |
| **Quotation** | Commercial comparison | Supplier, validity, offers, lines and terms |

Future families include statements, contracts, shipping documents, bank statements and configurable business forms.

## Multiple JSON profiles

One source document can produce multiple views without being processed again:

- canonical;
- invoice;
- purchase order;
- receipt;
- accounting;
- procurement;
- DIAN-oriented;
- SAT-oriented;
- evidence.

## Canonical JSON structure

~~~json
{
  "document": {},
  "classification": {},
  "issuer": {},
  "receiver": {},
  "participants": [],
  "references": [],
  "header": {},
  "lines": [],
  "taxes": {
    "line": [],
    "header": []
  },
  "totals": {},
  "payment": {},
  "delivery": {},
  "evidence": {},
  "validation": {},
  "processing": {}
}
~~~

The canonical contract deliberately separates header fields, detail lines, line taxes, header taxes, extracted values, calculated values, evidence and review state.

See [docs/DOCUMENT-MODEL.md](docs/DOCUMENT-MODEL.md) and [docs/DOCUMENT-PROFILES.md](docs/DOCUMENT-PROFILES.md).

## Architecture

~~~mermaid
flowchart LR
    A["PDF, image or scan"] --> B["WarThoth Engine"]
    B --> C["OCR and layout model"]
    C --> D["Canonical document"]
    D --> E["JSON profiles"]
    E --> F["API, folder, CLI or App"]
~~~

## Machine-learning strategy

The first production-oriented baseline is OCR plus **LayoutLMv3**, fine-tuned for document-family classification, semantic extraction, line grouping, tax grouping and country-profile fields.

The model predicts structured concepts. The Engine assembles the final JSON and applies deterministic validation.

Training is planned in Kaggle with licensed data, synthetic coverage and strict template-leakage prevention.

## Project status

**Planning and architecture phase.** No application implementation is included yet.

See the [15 epics and tasks](https://github.com/jmmana/WarThoth/issues).

## Documentation

- [Product](docs/PRODUCT.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Document model](docs/DOCUMENT-MODEL.md)
- [JSON profiles](docs/DOCUMENT-PROFILES.md)
- [ML training](docs/ML-TRAINING.md)
- [Dataset governance](docs/DATASET-GOVERNANCE.md)
- [Benchmark](docs/BENCHMARK.md)
- [Security](docs/SECURITY.md)
- [Roadmap](docs/ROADMAP.md)

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md).

## License

[Apache License 2.0](LICENSE). Built by [WarlockCode](https://warlockcode.com).