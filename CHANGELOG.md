# Changelog

All notable changes to WarThoth will be documented here.

## Unreleased

### Model

- Trained and measured v0.1, v0.2 and v0.3, LoRA fine-tunes of GLM-OCR. v0.3 meets 7 of its 9 targets: it still takes the tax office for the issuer in some real invoices. [What each version contains](docs/VERSIONS.md) · [Results](research/RESULTS.md)
- Added a trainer that resumes after a cut on Kaggle and Google Colab.
- Added `--contrast-cases` to the generator for v0.4: tax ids of invented authorities and software makers that are never the issuer, printed, zero, blank and absent withholdings, and 15 new designs, 3 of them for validation only. Without the option the output does not change.
- Updated both landing pages, which still described the project as design only.

### Engine

- An invoice whose issuer was read as the tax office now needs review. In 48 real invoices, v0.3 named the tax office as the issuer 18 times, and 16 of those had been accepted.

### Repository presentation

- Added the [social preview](art/warthoth-social.jpg) signed by Juan Castillo, [GitHub Sponsors](https://github.com/sponsors/jmmana) and [bilingual support](.github/SUPPORT.md) with separate forms for questions and ideas.

- Updated the Spanish and English landing pages with the two-tax invoice, purchase order, review flow, training and [Hugging Face distribution plan](docs/HUGGING-FACE.md). The shared WarlockCode Showcase renders navigation buttons and author cards. No model release is implied.

### Product specifications

- Documented [15 planned components](docs/COMPONENTS.md) and [cross-channel acceptance cases](docs/ACCEPTANCE.md). Separated local Desktop from team Web, with an integrated runtime, offline model import and explicit controls for distribution and training reuse.

### Research and reproducibility

- Indexed [all 35 countries in the Americas](research/AMERICAS.md) by available evidence and documented a line-item discrepancy in a Belize sample invoice. Updated the references for Cuba and Haiti.
- Added [47 Latin American sources by country](research/LATAM.md) and [37 international references](research/DATASETS.md) for invoice and receipt research. The catalogs cover capture methods, annotations, reuse constraints and duplicate checks. No third-party documents were imported.

- Documented the [WarThoth model family](model/README.md), the 0.9B pilot and the benchmark criteria for future Nano, 2B and 4B variants.
- Added the study protocol, comparison of ten candidates, plan for an independent WarThoth model and draft manuscript.
- Separated open and restricted experiments and documented evidence requirements for every benchmark attempt.
- Restored the WarThoth name beside the approved mark in both README headers.

### Planning foundation

- Defined WarThoth as a multi-document intelligence product.
- Added Engine, API, App, Schemas, Model and Kaggle boundaries.
- Defined canonical document model with header, details, line taxes, header taxes, totals, evidence and validation.
- Defined multiple JSON profile strategy.
- Added invoice, purchase-order, receipt, credit-note, debit-note, delivery-note and quotation scope.
- Added LayoutLMv3 training plan for Kaggle.
- Added dataset, model, benchmark, security and development documentation.
- Added 15 GitHub epics with user stories, tasks and acceptance criteria.
- Added Apache-2.0 license, contribution policy and issue/PR templates.