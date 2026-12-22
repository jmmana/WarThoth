# Contributing to WarThoth

WarThoth is currently in the architecture and planning phase.

## Before implementation

Contributions should align with the canonical model, multi-profile JSON strategy, Engine/API/App boundaries, dataset governance and [WarThoth training plan](docs/ML-TRAINING.md).

## Preferred contributions

- document-model review;
- DIAN/SAT field research with authoritative references;
- dataset licensing and annotation;
- Kaggle experiment design;
- evaluation methodology;
- human-review UX;
- security threat modeling;
- documentation and examples.

## Development rule

Do not add application code to the planning milestone. Implementation issues will be opened after the product and model contracts are approved.

## Issue format

Every implementation issue should state user story, scope, non-scope, acceptance criteria, evidence, dependencies and privacy/licensing impact.


## Document every test

Record the expected behavior, observed result, environment, failures and reproduction steps for each check. Describe anything left untested. For benchmarks and model experiments use the [run template](docs/BENCHMARK-RUN.md) for each attempt and follow the [evidence policy](docs/BENCHMARK.md). Link publishable results to [the register](research/RESULTS.md). Keep sensitive documents and individual private results in their authorized environment.
