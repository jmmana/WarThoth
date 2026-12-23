<div align="center">

<h1 align="center"><img src="art/warthoth-logo.png" alt="" width="112" align="middle">&nbsp;WarThoth</h1>

### From invoices, purchase orders and receipts to verifiable JSON.

One data structure for documents from different suppliers. WarThoth aims to preserve the source of each amount and check taxes line by line before your ERP receives the data.

<!-- jmmana/.github · Showcase · badges/snippet.md -->
<a href="https://github.com/jmmana/WarThoth/blob/main/README.en.md#invoice-example"><img alt="Invoice example" src="https://raw.githubusercontent.com/jmmana/WarThoth/badges/button-invoice-example.svg" height="36"></a>
<a href="https://github.com/jmmana/WarThoth/blob/main/README.en.md#hugging-face"><img alt="Hugging Face plan" src="https://raw.githubusercontent.com/jmmana/WarThoth/badges/button-hugging-face-plan.svg" height="36"></a>
<a href="https://github.com/jmmana/WarThoth/blob/main/research/RESULTS.md"><img alt="Benchmark" src="https://raw.githubusercontent.com/jmmana/WarThoth/badges/button-benchmark.svg" height="36"></a>

[![Status](https://img.shields.io/badge/stage-model%20in%20training-7C3AED)](docs/VERSIONS.md)
[![License](https://img.shields.io/badge/license-Apache--2.0-2563EB)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/jmmana/WarThoth?logo=github)](https://github.com/jmmana/WarThoth/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/jmmana/WarThoth)](https://github.com/jmmana/WarThoth/issues)
[![Sponsor Juan Castillo on GitHub](https://img.shields.io/badge/Sponsor-db61a2?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/jmmana)

**English** · [Español](README.md)

[Documents](#supported-document-families) · [JSON](#canonical-json-structure) · [Architecture](#architecture) · [Models](#model-family) · [Research](research/README.md) · [Roadmap](#roadmap)

</div>

---

> **Model in training.** Two versions are finished and v0.3 is being trained. The [engine](engine/README.md) already turns PDFs, photos and XML into JSON in local tests. There are no installers or downloadable weights yet. [What each version contains (Spanish)](docs/VERSIONS.md) · [Results](research/RESULTS.md)

## Invoice example

**Would you approve an invoice if the total matched but two items had their taxes swapped?** This fictional example shows the error we want to catch before an invoice reaches accounting.

| Invoice F-00017 · COP | Tax base | Rate | Correct VAT | Misread VAT |
| --- | ---: | ---: | ---: | ---: |
| Item A · 2 × 50,000 | 100,000 | 19% | 19,000 | 2,500 |
| Item B · 1 × 50,000 | 50,000 | 5% | 2,500 | 19,000 |
| **Total** | **150,000** | | **21,500** | **21,500** |

The grand total is **COP 171,500** in both cases. The system should flag both lines and preserve the original reading for comparison with the image.

~~~json
{
  "header": { "number": "F-00017", "currency": "COP" },
  "totals": { "extracted_grand_total": 171500, "calculated_grand_total": 171500 },
  "validation": {
    "status": "needs_review",
    "requires_review": true,
    "checks": [
      { "line_number": 1, "field": "tax", "extracted": 2500, "expected": 19000 },
      { "line_number": 2, "field": "tax", "extracted": 19000, "expected": 2500 }
    ]
  }
}
~~~

Illustrative response excerpt. [See the F1, F2 and O1 cases](docs/ACCEPTANCE.md) · [View JSON with the correct taxes](#canonical-json-structure)

## What is WarThoth?

WarThoth is an open-source document intelligence project by [WarlockCode](https://warlockcode.com), named after Thoth, the Egyptian god of writing and knowledge. Its goal is to let accounting, procurement and automation teams use the same JSON contract across supplier layouts.

| If you want to… | Start here | Where processing would happen |
| --- | --- | --- |
| Work offline | [Desktop](app/desktop/README.md) for Windows, macOS and Linux | On your device with installed weights |
| Automate a folder | [CLI and batches](docs/components/CLI.md) | On your machine or the selected server |
| Review and approve as a team | [Web](app/web/README.md) | On your organization’s server |
| Connect an ERP or bot | [REST API](api/README.md) and [SDKs](docs/components/SDK.md) | In the service you authorize |

## Hugging Face

**Hugging Face will host released weights.** The plan is to download a model once and process files on your device or server. The Desktop installer will bundle the runtime so you can work without separately installing Python, Ollama or Docker.

~~~mermaid
flowchart TD
    A["GitHub · release and checksums"] --> C["Verify the package"]
    B["Hugging Face · weights"] --> C
    D["Offline bundle"] --> C
    C -->|Compatible| E["Installed model"]
    C -->|Failed| I["Keep previous version"]
    E --> F["Local Engine"]
    G["Your PDFs and photos"] --> F
    F --> H["Local JSON and evidence"]
~~~

Downloading weights and submitting documents are separate operations. Local files stay on your device. An isolated network can import a complete bundle.

**Connection status** · The model repository ID and revision are pending. The setup guide below explains the planned publication and download process.

[Hub setup and distribution](docs/HUGGING-FACE.md) · [Configuration](docs/CONFIGURATION.md) · [Model manager](docs/components/MODELS.md) · [Issue #35](https://github.com/jmmana/WarThoth/issues/35)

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

| Profile | Intended use |
| --- | --- |
| Canonical | Shared envelope across all document families |
| Invoice, purchase order or receipt | Family-specific fields, participants, items and totals |
| Accounting and procurement | Tax bases, expected delivery, quantities, prices and reconciliation |
| Colombia · DIAN and Mexico · SAT | Proposed mappings for identifiers and fiscal fields. These profiles do not certify tax compliance. |
| Evidence | Page, location, text, confidence and origin of each field |

## Canonical JSON structure

A single invoice can feed several views from one extraction. F1 shows the correct amounts. Arithmetic validation and human approval will be recorded separately.

<details>
<summary><strong>Invoice F-00017 · header, line items, taxes and evidence</strong></summary>

~~~json
{
  "document": { "family": "invoice", "profile": "invoice" },
  "issuer": { "name": "Proveedor Ejemplo" },
  "receiver": { "name": "Cliente Ejemplo" },
  "header": {
    "number": "F-00017",
    "currency": "COP",
    "subtotal": 150000,
    "discount_total": 0,
    "charge_total": 0
  },
  "lines": [
    { "line_number": 1, "product_code": "A", "quantity": 2, "unit_price": 50000, "taxable_base": 100000, "line_total": 119000 },
    { "line_number": 2, "product_code": "B", "quantity": 1, "unit_price": 50000, "taxable_base": 50000, "line_total": 52500 }
  ],
  "taxes": {
    "line": [
      { "line_number": 1, "code": "IVA", "rate": 19, "taxable_base": 100000, "amount": 19000 },
      { "line_number": 2, "code": "IVA", "rate": 5, "taxable_base": 50000, "amount": 2500 }
    ],
    "header": [
      { "code": "IVA", "scope": "summary", "amount": 21500 }
    ]
  },
  "totals": {
    "extracted_subtotal": 150000,
    "calculated_subtotal": 150000,
    "extracted_tax_total": 21500,
    "calculated_tax_total": 21500,
    "extracted_grand_total": 171500,
    "calculated_grand_total": 171500,
    "reconciliation_status": "matched"
  },
  "evidence": {
    "invoice_number": { "page": 1, "text": "F-00017", "bounding_box": [0.62, 0.08, 0.83, 0.12] }
  },
  "validation": { "status": "validated", "requires_review": true }
}
~~~

The header summarizes the VAT already in the lines. Adding it again would double count tax. This case requires human approval before export to an ERP.

</details>

<details>
<summary><strong>Order OC-00008 · buyer, delivery and requested quantities</strong></summary>

~~~json
{
  "document": { "family": "purchase_order", "profile": "procurement" },
  "header": { "number": "OC-00008", "currency": "COP" },
  "participants": [
    { "role": "buyer", "name": "Cliente Ejemplo" },
    { "role": "supplier", "name": "Proveedor Ejemplo" }
  ],
  "delivery": { "requested_date": "2027-01-15", "destination": "Bodega A" },
  "lines": [
    { "line_number": 1, "product_code": "A", "requested_quantity": 2, "unit_price": 50000 }
  ],
  "totals": { "extracted_grand_total": 100000 }
}
~~~

</details>

<details>
<summary>See the shared canonical envelope</summary>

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

</details>

These examples are fictional. The design distinguishes absent, unreadable, derived, inapplicable and unsupported data. Each revision should preserve available confidence, original evidence and the model, schema and profile versions.

[Document contract](docs/DOCUMENT-MODEL.md) · [JSON profiles](docs/DOCUMENT-PROFILES.md) · [Visual editor](docs/components/EDITOR.md)

## Architecture

The [Engine](engine/README.md) will apply the same rules in both paths. Local processing can run without a server. Web and integrations use the organization’s API.

~~~mermaid
flowchart TD
    A["Desktop · CLI · folders"] --> C["Local Engine"]
    B["Web · ERP · SDK"] --> D["API REST"]
    D --> E["Server Engine"]
    C --> F{"Checks passed?"}
    E --> F
    F -->|Yes| G["Apply delivery policy"]
    F -->|No| H["Review source evidence"]
    H --> I["Correct and validate"]
    I --> F
    G --> J["Authorized JSON"]
~~~

Each environment retains its own documents. The shared part of the diagram describes the decision process in either environment. [Architecture and states](docs/ARCHITECTURE.md) · [Configuration](docs/CONFIGURATION.md)

## Product components

| Goal | Planned components |
| --- | --- |
| Work offline | [Desktop](app/desktop/README.md) · [Model manager](docs/components/MODELS.md) · [CLI and folders](docs/components/CLI.md) |
| Review as a team | [Web](app/web/README.md) · [Visual JSON editor](docs/components/EDITOR.md) · [Opt-in learning from corrections](docs/components/CORRECTIONS.md) |
| Build integrations | [Engine](engine/README.md) · [REST API](api/README.md) · [Python, .NET and JavaScript SDKs](docs/components/SDK.md) · [MCP](docs/components/MCP.md) · [Webhooks](docs/components/NOTIFICATIONS.md) |
| Deploy and automate | [UiPath, Excel and Power BI](docs/components/INTEGRATIONS.md) · [Docker](docs/components/DEPLOYMENT.md) · [Packages and weights](docs/components/DISTRIBUTION.md) |
| Explore synthetic examples | [Public playground](docs/components/PLAYGROUND.md) |

[All 15 specifications in Spanish](docs/COMPONENTS.md) · [Acceptance cases](docs/ACCEPTANCE.md) · [Tracking epic](https://github.com/jmmana/WarThoth/issues/24)

## Training our own document model

The first study will examine Spanish-language invoices from unseen issuers and layouts. We will compare [ten candidates](research/MODELS.md) to choose a compact base and complementary teachers. Selection depends on line accuracy, execution cost and distribution rights.

**Data sources.** Explore the [35 countries of the Americas](research/AMERICAS.md), [47 Latin American sources](research/LATAM.md) and [37 international references](research/DATASETS.md). The Spanish catalogs distinguish photos, scans, PDFs and simulations, and identify which fields each source can help check. Each use requires a permissions review.

~~~mermaid
flowchart TD
    A["Authorized documents"] --> B["Split by issuer and layout"]
    B --> C["Training data"]
    C --> D["Teacher suggestions"]
    C --> E["Human labels and optional XML"]
    D --> F["Verify fields and rows"]
    E --> F
    F --> G["Fine-tune WarThoth"]
    B --> H["Independent held-out test"]
    G --> I["Evaluate without teachers"]
    H --> I
~~~

Paired XML can help verify visible fields where available. The visual test will also include photos without XML. The [open Kaggle experiment](kaggle/README.md) will remain separate from restricted data and weights. Purchase orders require an independent evaluation.

[Research protocol](research/README.md) · [Paper draft and abstract](research/MANUSCRIPT.md#abstract) · [Training plan](docs/ML-TRAINING.md) · [Research epic](https://github.com/jmmana/WarThoth/issues/16)

## Model family

**WarThoth 0.9B comes first.** It is a fine-tuned [GLM-OCR](https://huggingface.co/zai-org/GLM-OCR), an open model. The goal is to run one variant locally and keep the same JSON contract when switching models.

| Proposed variant | Goal | Priority |
| --- | --- | --- |
| **WarThoth Nano** | Process documents on CPUs with limited memory | Future |
| **WarThoth 0.9B** | Balance accuracy, speed and memory use on local hardware | [v0.2 finished, v0.3 in training](docs/VERSIONS.md) |
| **WarThoth 2B** | Reconstruct complex tables and line items that span pages | Future |
| **WarThoth 4B** | Reduce critical errors in business documents with multiple taxes and withholdings | Future |

Sizes are approximate targets. No weights have been released. The [family plan](model/README.md) describes the benchmark criteria for each variant.

## Benchmark

**What share of documents could be processed automatically at a fixed limit on critical errors?** We will measure coverage, accepted-document risk, line and tax accuracy, latency and memory. The run record will include failed attempts. External scores will be labeled separately from WarThoth measurements.

[Results register](research/RESULTS.md) · [Evaluation policy](docs/BENCHMARK.md) · [Run record](docs/BENCHMARK-RUN.md)

## Roadmap

| Work | Status and evidence |
| --- | --- |
| Product and contracts | [15 specifications](docs/COMPONENTS.md) and [planned acceptance tests](docs/ACCEPTANCE.md) documented |
| Data and training | [v0.1 and v0.2 measured, v0.3 in training](docs/VERSIONS.md). v0.2 met 3 of its 6 targets |
| Engine | [PDF, photo, XML and folder reading with a local API](engine/README.md), in testing |
| Apps and integrations | [Implementation plan](https://github.com/jmmana/WarThoth/issues/24) |
| Packages and weights | [Distribution planned](docs/components/DISTRIBUTION.md) on Hugging Face, PyPI, npm and NuGet |
| Public beta | [Release criteria](https://github.com/jmmana/WarThoth/issues/1) pending |

[Full roadmap](docs/ROADMAP.md) · [Open issues](https://github.com/jmmana/WarThoth/issues) · [Changelog](CHANGELOG.md)

## Documentation

- [Product](docs/PRODUCT.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Document model](docs/DOCUMENT-MODEL.md)
- [JSON profiles](docs/DOCUMENT-PROFILES.md)
- [ML training](docs/ML-TRAINING.md) · [Hugging Face setup](docs/HUGGING-FACE.md) · [Configuration](docs/CONFIGURATION.md)
- [Dataset governance](docs/DATASET-GOVERNANCE.md)
- [Benchmark](docs/BENCHMARK.md)
- [Security](docs/SECURITY.md)
- [Roadmap](docs/ROADMAP.md)

## Contributing

[Ask a question](https://github.com/jmmana/WarThoth/discussions/categories/q-a) · [Share an idea](https://github.com/jmmana/WarThoth/discussions/categories/ideas) · [Get help](.github/SUPPORT.md) · [Sponsor Juan Castillo](https://github.com/sponsors/jmmana)

Review the [invoice case](docs/ACCEPTANCE.md), suggest datasets with clear permissions or help define fields for a country. See the [issues](https://github.com/jmmana/WarThoth/issues), [contribution guide](CONTRIBUTING.md) and [repository rules](AGENTS.md).

## Security

Use fictional examples in public issues. Keep customer invoices, tax identifiers, credentials and sensitive screenshots private. [Security](docs/SECURITY.md) · [Data governance](docs/DATASET-GOVERNANCE.md)

## License

[Apache 2.0](LICENSE) covers this repository. Datasets and model weights have their own terms. A [WarlockCode](https://warlockcode.com) project.

## Built by

<div align="center">

<a href="https://www.linkedin.com/in/jmmana/"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jmmana/WarThoth/badges/author-dark.svg"><img alt="Built by Juan Manuel Castillo Pinto" src="https://raw.githubusercontent.com/jmmana/WarThoth/badges/author-light.svg"></picture></a>

<a href="https://www.linkedin.com/in/jmmana/"><img alt="LinkedIn" src="https://raw.githubusercontent.com/jmmana/WarThoth/badges/linkedin.svg" height="36"></a>
<a href="https://wa.me/573502732433?text=Hi%20Juan%2C%20I%20found%20WarThoth%20on%20GitHub"><img alt="WhatsApp" src="https://raw.githubusercontent.com/jmmana/WarThoth/badges/whatsapp.svg" height="36"></a>
<a href="https://t.me/WarlockJuan"><img alt="Telegram" src="https://raw.githubusercontent.com/jmmana/WarThoth/badges/telegram.svg" height="36"></a>
<a href="mailto:jmmana@gmail.com"><img alt="jmmana@gmail.com" src="https://raw.githubusercontent.com/jmmana/WarThoth/badges/email.svg" height="36"></a>
<a href="https://warlockcode.com"><img alt="warlockcode.com" src="https://raw.githubusercontent.com/jmmana/WarThoth/badges/website.svg" height="36"></a>

</div>
