# WarThoth Agent and Repository Policy

## Current phase

WarThoth is in product-definition and architecture phase.

Do not create application code, model training code or deployment code until the corresponding epic is approved.

Approved on 2026-12-22: contract, evaluation, synthetic data and training code for the first invoice pilot (#4, #13, #17, #18, #19, #22), under `model/` and `schemas/`. Application and deployment code still need approval.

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

## Benchmark evidence

Document every test, trial, failure, exclusion, regression and rerun. For ordinary changes record the checks, expected and observed results, failures and untested areas in the issue or pull request. For experimental runs follow [the benchmark protocol](docs/BENCHMARK.md) and create a [run record](docs/BENCHMARK-RUN.md) per attempt. Link public claims to the [results register](research/RESULTS.md). Keep full restricted evidence in the authorized environment. Include only cleared artifacts in public records. Label proposals, synthetic examples and external scores accurately.

## Repository presentation

README and analytics follow https://github.com/jmmana/.github/blob/main/STANDARD.md. Preserve the approved WarThoth logo and text title, Spanish landing page and English edition. Keep package lists empty until releases are verifiable. Link to the Hugging Face distribution plan until the authorized model repository and revision are confirmed. Never present a design, hand-written example or third-party score as a WarThoth result.
