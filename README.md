# WarThoth

<p align="center"><strong>Open-source document intelligence for trustworthy business data</strong></p>

<p align="center">Turn invoices, purchase orders, receipts and business documents into validated JSON.</p>

<p align="center"><strong>Powered by WarlockCode</strong></p>

## What is WarThoth?

WarThoth is a local-first document intelligence platform inspired by Thoth, the Egyptian god of writing, knowledge and records.

It processes business documents and produces one or more structured JSON representations that software can safely consume. The first release will support invoices and purchase orders, followed by receipts, credit notes, debit notes, delivery notes and other operational documents.

WarThoth is a complete product, not only a machine-learning checkpoint:

- WarThoth Engine: ingestion, OCR, model inference, normalization, validation and JSON generation.
- WarThoth API: HTTP interface for ERPs, RPA workflows, accounting systems and integrations.
- WarThoth App: human review workspace with visual evidence and corrections.
- WarThoth Model: specialized document-understanding models trained and evaluated reproducibly.
- WarThoth Schemas: versioned structures for multiple document families and country profiles.

## The central idea

A company should be able to place a document in a folder, upload it through an API, or drag it into the App and receive a reliable result:

~~~text
Document → classification → OCR and layout understanding → semantic extraction
          → selected JSON structure → validation → review when necessary
~~~

## Supported document families

WarThoth will not be limited to invoices.

### Financial documents

- invoices;
- receipts;
- credit notes;
- debit notes;
- tax documents;
- expense documents.

### Procurement and operations

- purchase orders;
- quotations;
- delivery notes;
- goods-received notes;
- statements of account;
- payment requests.

### Future document families

- contracts;
- shipping documents;
- bank statements;
- identity and registration documents;
- configurable business forms.

Each family has its own JSON structure while sharing common concepts such as parties, dates, references, lines, taxes, totals, currency, evidence and validation.

## Multiple JSON outputs

The same source document can produce different views without processing it again:

- canonical JSON: neutral normalized representation;
- invoice JSON: header, lines, taxes, totals and payment;
- purchase-order JSON: buyer, supplier, requested items, delivery and terms;
- receipt JSON: merchant, payment, items and total;
- accounting JSON: accounts, tax bases, tax amounts and posting hints;
- country-profile JSON: DIAN-oriented or SAT-oriented fields;
- evidence JSON: bounding boxes, OCR text, confidence and model provenance.

The selected structure is controlled by a versioned schema and a requested document profile.

## Why WarThoth?

Existing open-source models can read text or predict document fields. WarThoth combines the model with the product layer that companies actually need:

- local-first privacy;
- document-family classification;
- multiple versioned JSON contracts;
- header, detail, line-tax and header-tax separation;
- arithmetic reconciliation;
- source evidence for every important field;
- confidence and human-review routing;
- DIAN and SAT-oriented mappings;
- folder processing, CLI, API and App;
- public Kaggle training and evaluation;
- reproducible model cards and dataset cards.

## Planned interfaces

### Folder mode

Drop files into an input directory. WarThoth classifies each document, selects the schema and writes the requested JSON, validation report and optional annotated preview.

### API mode

Upload a document with a requested profile such as invoice, purchase-order or auto. The API returns a result or a job identifier.

### CLI mode

~~~bash
warthoth inspect ./documents
warthoth extract invoice.pdf --profile invoice
warthoth extract order.pdf --profile purchase-order
~~~

### App mode

Drag a document into the review workspace, inspect the source evidence, correct uncertain fields and approve the structured result.

## Initial machine-learning direction

The first production-oriented baseline is OCR plus LayoutLMv3 for document classification, token labeling and field extraction. The Engine assembles the final JSON and performs deterministic validation.

We will fine-tune open pretrained checkpoints in Kaggle. We will not train a foundation model from scratch. Donut and other models may be research baselines, but they do not replace the core Engine contract unless they improve accuracy, traceability and validation.

## Project status

Planning and architecture phase. No application code is included yet.

This repository currently defines the product, architecture, document families, JSON contracts, training plan, dataset governance and implementation backlog.

## Repository map

~~~text
docs/
├── ARCHITECTURE.md
├── DECISIONS.md
├── DOCUMENT-MODEL.md
├── DOCUMENT-PROFILES.md
├── ML-TRAINING.md
├── PRODUCT.md
├── ROADMAP.md
├── SECURITY.md
└── DATASET-GOVERNANCE.md
~~~

## License

Apache-2.0. Dataset, checkpoint and third-party dependency licenses will be documented separately before distribution.
