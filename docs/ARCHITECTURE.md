# WarThoth Architecture

## Product boundary

WarThoth is divided into four products sharing one contract:

~~~text
Folder / CLI / Integrations
          |
          v
     WarThoth API
          |
          v
    WarThoth Engine
 OCR · classifier · model · normalizer · validator
          |
          v
 Canonical document + selected JSON profile
          |
          v
      WarThoth App
 review, correction, approval and export
~~~

## Engine responsibilities

The Engine is the only component allowed to process documents:

1. ingest and identify a document;
2. normalize pages and image quality;
3. run OCR and capture coordinates;
4. classify the document family;
5. select the requested or automatic JSON profile;
6. run the model;
7. assemble the selected structure;
8. calculate confidence;
9. validate schema and business mathematics;
10. produce a review decision;
11. return an immutable processing result.

The API, CLI, folder watcher and App must not duplicate extraction logic.

## Profile selection

A document has:

- document family: invoice, purchase-order, receipt, credit-note, debit-note or delivery-note;
- country profile: neutral, CO-DIAN-oriented, MX-SAT-oriented or another future profile;
- output profile: canonical, accounting, procurement, tax, evidence or custom approved schema;
- schema version.

## Processing states

~~~text
received → classified → queued → processing → extracted → validated
                                                     |
                                                     ├── approved
                                                     ├── needs_review
                                                     └── failed
~~~

Every transition must be observable and idempotent.

## Deployment modes

- embedded Python package;
- local API service;
- batch worker;
- Docker deployment.

## Design rules

- canonical JSON is versioned;
- raw OCR and model output remain separate from normalized output;
- important fields preserve source evidence;
- validation never silently replaces an extracted value;
- country rules remain isolated from the neutral model;
- model versions are recorded in every result;
- document families are extensible without breaking existing profiles.
