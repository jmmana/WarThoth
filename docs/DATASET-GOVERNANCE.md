# Dataset Governance

## Objective

Build a legally usable and scientifically credible multi-family dataset without publishing private invoices or undocumented third-party documents.

The [Americas index](../research/AMERICAS.md) distinguishes document collections from format guides. The [Latin American directory](../research/LATAM.md) and [international catalog](../research/DATASETS.md) list candidates. Before importing any files, document permissions for the intended use in a [dataset card](DATASET-CARD.md). Check rights to images, annotations and code separately.

## Accepted sources

- public datasets with terms compatible with the specific use;
- restricted sources used only for the operations and environments covered by their authorization;
- synthetic documents from documented templates;
- user-contributed documents with explicit consent;
- de-identified documents with provenance and permission.

## Prohibited sources

- private documents uploaded without consent;
- scraped documents with unclear rights;
- data that cannot be de-identified;
- any use, upload or distribution beyond the permission granted for that operation.

## Permissions by operation

Record training, evaluation, third-party processing, publication of aggregates, redistribution of examples, use of teacher predictions and release of weights or adapters separately. Unknown permissions stay out of the affected operation. Keep original permissions and private inventories in the authorized environment.

The public track uses independent synthetic examples or cleared sources. Restricted material stays out of Kaggle, hosted APIs, public notebooks, GitHub and public test logs. This includes XML, labels, snippets, screenshots, file names, identifying metadata and cached outputs. A private notebook still sends data to a third party. Keep restricted checkpoints and all descendants separate from open releases. Review memorization and release rights independently.

## Evidence and publication

[Record every attempt](BENCHMARK-RUN.md) in the appropriate environment. Publish only authorized information with disclosure review for small groups. Distinguish issuer from recipient, and unique documents from repeated renders. Audit agreement between document images and XML when available. See the [research protocol](../research/README.md).

## Annotation units

Annotations represent page, token, box, semantic field, line membership, tax membership, normalized value, source value, ambiguity and review state.

## Split policy

Supplier templates and near-duplicates must not leak between training and test. Robustness experiments must be labeled separately.

## Dataset card

Every dataset must state source, license, coverage, privacy treatment, annotation method, bias, intended use, prohibited use and immutable version.

## Synthetic data

Synthetic data is allowed for coverage and regression tests. Public benchmark claims must distinguish synthetic performance from real-document performance.
