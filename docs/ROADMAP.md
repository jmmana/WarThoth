# WarThoth Roadmap

## EPIC 1 — Product and domain foundation

Define the product, supported document families, users, non-goals and success criteria.

## EPIC 2 — Canonical document contract

Define the shared envelope, parties, header, details, line taxes, header taxes, totals, evidence and validation.

## EPIC 3 — JSON profiles

Define family profiles, business profiles and country-oriented profiles with independent versioning.

## EPIC 4 — DIAN and SAT-oriented mappings

Document Colombia and Mexico mappings without claiming official certification.

## EPIC 5 — Dataset governance

Define licensed data, synthetic data, annotation, split policy, privacy, provenance and dataset cards.

## EPIC 6 — OCR and preprocessing

Define PDF pages, image quality, OCR tokens, coordinates, language and pluggable OCR contracts.

## EPIC 7 — Training the WarThoth model

Start with **WarThoth 0.9B** as the first [model family](../model/README.md) target. Compare bases and teachers, verify labels and evaluate the student locally. Use Kaggle for the reproducible open track. Consider Nano for CPU constraints, 2B for complex tables and 4B for critical extraction errors if the benchmark shows a need. [Training plan](ML-TRAINING.md) · [#4](https://github.com/jmmana/WarThoth/issues/4)

## EPIC 8 — WarThoth Engine

Implement ingestion, classification, profile selection, extraction, normalization, evidence, validation and review decisions.

## EPIC 9 — Folder and batch processing

Define input/output directories, retries, idempotency, quarantine, profiles and batch reports.

## EPIC 10 — WarThoth API

Define uploads, synchronous/asynchronous jobs, profile selection, results, health, versioning and authentication.

## EPIC 11 — WarThoth App

Define shared review, confidence highlighting, evidence overlays, corrections, approval and exports for [Web](../app/web/README.md) and [Desktop](../app/desktop/README.md).

## EPIC 12 — Quality and observability

Define benchmarks, regression gates, logs, metrics, traces and reproducibility.

## EPIC 13 — Security and privacy

Define local-first defaults, retention, redaction, threat model, audit and secure integration.

## EPIC 14 — Packaging

Define CLI, Docker, Python package, examples and installation paths.

## EPIC 15 — Public beta

Publish model card, dataset card, benchmark report, demo, documentation and release checklist.

## EPIC 16 — Research and publication

[Research epic](https://github.com/jmmana/WarThoth/issues/16) · [Study protocol](../research/README.md) · [Run register](../research/RESULTS.md) · [Manuscript](../research/MANUSCRIPT.md)

Research starts with dataset rights and study design. Compare compact systems on the same documents, train an independent student, document all trials and publish authorized findings with reproducible evidence. Track preprint, submission and peer review separately.

## EPIC 17 — End-to-end product experience

[Tracking epic](https://github.com/jmmana/WarThoth/issues/24) · [All 15 components](COMPONENTS.md) · [Acceptance plan](ACCEPTANCE.md)

Connect the existing Engine, REST, folder and Web work with the new Desktop, model management, deployment, integration, review, demonstration and distribution stories. Test the local and enterprise paths with the same fictional cases. Release each channel only with its own compatibility and privacy evidence.

## Planning rule

No application code is part of the current milestone. Implementation begins after the model contract, profile strategy and dataset governance are approved.
