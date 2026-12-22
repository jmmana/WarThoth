# WarThoth Agent and Repository Policy

## Current phase

WarThoth is in product-definition and architecture phase.

Do not create application code, model training code or deployment code until the corresponding epic is approved.

## Product boundaries

The repository must preserve these boundaries:

- Engine: document processing and validation;
- API: integration surface;
- App: human review;
- Schemas: versioned JSON contracts;
- Model: checkpoints, cards and evaluation metadata;
- Kaggle: reproducible training and benchmarks.

## Document scope

The product supports invoices, purchase orders, receipts, credit notes, debit notes, delivery notes and future business documents.

Do not design the product as invoice-only.

## JSON rules

- Every output records document family, profile and version.
- Header taxes and line taxes remain separate.
- Extracted and calculated totals remain separate.
- Missing, unreadable, unsupported and not-applicable are distinct states.
- Every important value can preserve evidence and confidence.

## Data rules

Never commit private invoices, personal data or undocumented third-party datasets. Use synthetic or de-identified examples.

## Documentation rules

Every new capability must update its product contract, architecture impact, privacy impact and acceptance criteria. Claims about DIAN or SAT must be described as mappings or extraction profiles, never as tax certification.