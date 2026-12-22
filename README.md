<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/logo-dark.svg">
  <img alt="WarThoth" src="docs/assets/logo-light.svg" width="420">
</picture>

### The open-source document intelligence engine for business automation.

Turn invoices, purchase orders, receipts and operational documents into validated, evidence-aware JSON.

<p>
  <a href="https://github.com/jmmana/WarThoth/issues"><img alt="Roadmap" src="https://img.shields.io/badge/roadmap-in%20planning-7C3AED"></a>
  <a href="https://github.com/jmmana/WarThoth/blob/main/LICENSE"><img alt="License" src="https://img.shields.io/badge/license-Apache--2.0-3B82F6"></a>
  <a href="https://github.com/jmmana/WarThoth/blob/main/docs/ML-TRAINING.md"><img alt="Model" src="https://img.shields.io/badge/model-LayoutLMv3-F59E0B"></a>
  <a href="https://github.com/jmmana/WarThoth"><img alt="Built by WarlockCode" src="https://img.shields.io/badge/built%20by-WarlockCode-111827"></a>
</p>

<p>
  <strong>English</strong> · <a href="README.es.md">Español</a>
</p>

<p>
  <a href="#why-warthoth">Why WarThoth</a> ·
  <a href="#supported-documents">Documents</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#roadmap">Roadmap</a> ·
  <a href="#join-the-project">Contribute</a>
</p>

</div>

## Why WarThoth?

A company receives a PDF, scan or photograph. Its accounting, procurement or automation system needs reliable structured data.

WarThoth is designed to make that path local, auditable and reusable:

~~~text
Document → classify → OCR and layout understanding → extract
          → choose JSON profile → validate → review if necessary
~~~

WarThoth is not only an OCR wrapper and not only a model checkpoint. It is a product composed of a shared Engine, versioned schemas, an API, a review App and reproducible model training.

## Supported documents

WarThoth is intentionally broader than invoice extraction.

| Family | Initial purpose | Main output |
| --- | --- | --- |
| Invoices | Accounts payable, accounting and tax workflows | Header, lines, taxes, totals, payment |
| Purchase orders | Procurement and order automation | Buyer, supplier, requested lines, delivery, terms |
| Receipts | Expense and payment capture | Merchant, payment, items, paid total |
| Credit notes | Adjustments and returns | Referenced invoice, reason, adjusted values |
| Debit notes | Additional charges and adjustments | Referenced invoice, reason, added values |
| Delivery notes | Inventory and receiving | Ship-to, delivered quantities, pending quantities |
| Quotations | Sales and purchasing comparison | Supplier, validity, offers, lines, terms |

Future families include statements of account, contracts, shipping documents, bank statements and configurable business forms.

## Multiple JSON profiles

One source document can produce several approved views without being processed again:

| Profile | Intended consumer |
| --- | --- |
| Canonical | Stable neutral contract shared by every family |
| Invoice | Header, detail, line taxes, header taxes, totals and payment |
| Purchase order | Buyer, supplier, requested items, delivery and terms |
| Accounting | Tax bases, taxes, posting hints and reconciliation |
| Procurement | Supplier, lines, quantities, prices and delivery |
| DIAN-oriented | Colombian identifiers and electronic-invoice concepts |
| SAT-oriented | Mexican CFDI and fiscal concepts |
| Evidence | OCR text, boxes, confidence and model provenance |

Read the complete strategy in [docs/DOCUMENT-PROFILES.md](docs/DOCUMENT-PROFILES.md).

## The document contract

The canonical result separates concepts that are frequently mixed by generic OCR tools:

- document classification and profile;
- issuer, receiver, buyer, supplier, payer and ship-to parties;
- header fields and detail lines;
- taxes by line and taxes at document level;
- extracted values and calculated values;
- source evidence and confidence;
- validation state and human-review state.

WarThoth will preserve the extracted amount even when the calculated amount disagrees. It will report the difference instead of hiding it.

See [docs/DOCUMENT-MODEL.md](docs/DOCUMENT-MODEL.md).

## What makes WarThoth different?

Open-source models already read text, recognize layouts or extract fields. WarThoth adds the product layer required for real automation:

| Capability | WarThoth direction |
| --- | --- |
| Privacy | Local-first inference; documents do not need to leave the organization |
| Multiple documents | One Engine for invoices, orders, receipts and operational documents |
| Multiple outputs | Canonical, family, accounting, procurement, tax and evidence profiles |
| Trust | Confidence, bounding boxes, provenance and review routing |
| Fiscal structure | Header taxes and line taxes are separate |
| Accuracy | Deterministic schema and arithmetic validation |
| Integration | Folder mode, CLI, REST API, Docker and App |
| Reproducibility | Kaggle notebooks, dataset cards, model cards and public metrics |

## Architecture

~~~mermaid
flowchart LR
    A["PDF, image or scan"] --> B["WarThoth Engine"]
    B --> C["OCR and layout model"]
    C --> D["Canonical document"]
    D --> E["JSON profiles"]
    E --> F["API, folder, CLI or App"]
~~~

### WarThoth Engine

The shared processing core:

1. ingests and identifies the document;
2. normalizes pages and image quality;
3. runs OCR with coordinates;
4. classifies the document family;
5. selects the requested or automatic profile;
6. runs the model;
7. assembles canonical fields;
8. validates schema and arithmetic;
9. produces evidence, confidence and review state.

### Interfaces

- **Folder mode:** place files in an input directory and receive JSON plus validation results.
- **CLI:** process one file or a batch from a terminal.
- **API:** upload a document and request a profile from an application or ERP.
- **App:** review the source and extracted values side by side.

The interfaces consume the same Engine. They do not implement extraction independently.

## Machine-learning strategy

The first production-oriented baseline is OCR plus **LayoutLMv3** fine-tuned for:

- document-family classification;
- semantic field extraction;
- line-item grouping;
- tax grouping;
- country-profile fields.

The model predicts structured concepts. The Engine assembles the final JSON and performs deterministic validation.

Training will be reproducible in Kaggle using licensed datasets, synthetic coverage and strict train/test separation. See [docs/ML-TRAINING.md](docs/ML-TRAINING.md).

## Try the planned workflows

### Folder mode

~~~text
/input
  invoice-001.pdf
  purchase-order-014.jpg

/output
  invoice-001.invoice.json
  purchase-order-014.purchase-order.json
  batch-report.json
~~~

### API mode

~~~text
POST /documents/extract
profile: auto | invoice | purchase-order | receipt | accounting | evidence
~~~

### CLI mode

~~~bash
warthoth inspect ./documents
warthoth extract invoice.pdf --profile invoice
warthoth extract order.pdf --profile purchase-order
~~~

These commands document the intended interface. Implementation begins in the Engine and API epics.

## Project status

**Planning and architecture phase.**

No application implementation is included yet. The repository establishes the product contract, architecture, JSON profiles, training plan, governance and delivery backlog before code is written.

## Roadmap

| Stage | Outcome |
| --- | --- |
| Foundation | Product scope, architecture and canonical document model |
| Profiles | Invoice, purchase-order, receipt, note and delivery JSON contracts |
| Governance | Dataset licensing, annotation and privacy policy |
| Model | LayoutLMv3 Kaggle baseline and public evaluation |
| Engine | Ingestion, classification, extraction, normalization and validation |
| Interfaces | Folder mode, CLI, API and human-review App |
| Beta | Model card, dataset card, benchmark report and reproducible demo |

[View the 15 epics and tasks](https://github.com/jmmana/WarThoth/issues).

## Repository map

~~~text
engine/          Shared document-processing core
api/             REST API boundary
app/             Human-review application boundary
schemas/         Versioned canonical and profile contracts
model/           Model cards, checkpoints and evaluation metadata
kaggle/          Training and benchmark workspace
docs/            Architecture, governance, profiles and roadmap
.github/         Issue and contribution templates
~~~

## Documentation

- [Product definition](docs/PRODUCT.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Canonical document model](docs/DOCUMENT-MODEL.md)
- [JSON profile strategy](docs/DOCUMENT-PROFILES.md)
- [ML training plan](docs/ML-TRAINING.md)
- [Dataset governance](docs/DATASET-GOVERNANCE.md)
- [Security baseline](docs/SECURITY.md)
- [Architecture decisions](docs/DECISIONS.md)
- [Roadmap](docs/ROADMAP.md)

## Join the project

- Star the repository if you want an open-source alternative for document automation.
- Review the [epics](https://github.com/jmmana/WarThoth/issues) and propose domain corrections.
- Contribute authoritative DIAN/SAT field references.
- Help design licensed datasets and evaluation methodology.
- Open an issue for a document family, profile or integration.

Read [CONTRIBUTING.md](CONTRIBUTING.md) before contributing.

## License

[Apache License 2.0](LICENSE). WarThoth is built by [WarlockCode](https://warlockcode.com) to remain open and useful.

## Built by WarlockCode

<div align="center">

<a href="https://github.com/jmmana"><img alt="GitHub" src="https://img.shields.io/badge/GitHub-jmmana-181717?logo=github"></a>
<a href="https://www.linkedin.com/in/jmmana/"><img alt="LinkedIn" src="https://img.shields.io/badge/LinkedIn-Juan%20Manuel-0A66C2?logo=linkedin"></a>
<a href="https://warlockcode.com"><img alt="WarlockCode" src="https://img.shields.io/badge/WarlockCode-website-7C3AED"></a>

</div>
