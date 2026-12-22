# Dataset Governance

## Objective

Build a legally usable and scientifically credible multi-family dataset without publishing private invoices or undocumented third-party documents.

## Accepted sources

- public datasets with compatible licenses;
- synthetic documents from documented templates;
- user-contributed documents with explicit consent;
- de-identified documents with provenance and permission.

## Prohibited sources

- private documents uploaded without consent;
- scraped documents with unclear rights;
- data that cannot be de-identified;
- datasets whose licenses do not allow training or redistribution.

## Annotation units

Annotations represent page, token, box, semantic field, line membership, tax membership, normalized value, source value, ambiguity and review state.

## Split policy

Supplier templates and near-duplicates must not leak between training and test. Robustness experiments must be labeled separately.

## Dataset card

Every dataset must state source, license, coverage, privacy treatment, annotation method, bias, intended use, prohibited use and immutable version.

## Synthetic data

Synthetic data is allowed for coverage and regression tests. Public benchmark claims must distinguish synthetic performance from real-document performance.
