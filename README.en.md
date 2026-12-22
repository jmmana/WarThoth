<div align="center">

<h1 align="center"><img src="art/warthoth-logo.png" alt="" width="112" align="middle">&nbsp;WarThoth</h1>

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
- [**WarThoth Model**](#model-family) covers the planned variants for local document extraction.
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

## Training our own document model

WarThoth aims to run a compact document model locally without a per-page API fee. Our first study covers Spanish-language invoices. Purchase orders need a separate evaluation. A correct grand total can hide taxes assigned to the wrong items, so we measure both automatic acceptance coverage and errors among accepted invoices.

We plan to compare [ten candidates](research/MODELS.md). Multiple teachers can suggest training labels for review. We will fine-tune a compatible base and evaluate the resulting WarThoth model independently on held-out issuers and layouts, with the teachers disconnected. The Engine assembles the JSON profiles, preserves evidence and reconciles totals. The base and parameter count remain open.

**[Research protocol](research/README.md) · [Paper draft and abstract](research/MANUSCRIPT.md#abstract) · [Training plan](docs/ML-TRAINING.md) · [Publication track](https://github.com/jmmana/WarThoth/issues/16)**

## Model family

**WarThoth 0.9B is the first candidate.** The goal is to run one variant locally and keep the same JSON contract when switching models.

| Proposed variant | Goal | Priority |
| --- | --- | --- |
| **WarThoth Nano** | Process documents on CPUs with limited memory | Future |
| **WarThoth 0.9B** | Balance accuracy, speed and memory use on local hardware | First pilot |
| **WarThoth 2B** | Reconstruct complex tables and line items that span pages | Future |
| **WarThoth 4B** | Reduce critical errors in business documents with multiple taxes and withholdings | Future |

Sizes are approximate targets. No weights have been released. The [family plan](model/README.md) describes the benchmark criteria for each variant.

## Benchmark

Every trial will record inputs, model revision, hardware, expected and observed outcomes, failures and reproduction steps. **No WarThoth measurements have been published yet.**

[Results register](research/RESULTS.md) · [Evaluation policy](docs/BENCHMARK.md) · [Run record](docs/BENCHMARK-RUN.md)

## Project status

**Planning and architecture phase.** No application implementation is included yet.

See the [epics and tasks](https://github.com/jmmana/WarThoth/issues).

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