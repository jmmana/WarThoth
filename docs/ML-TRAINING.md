# WarThoth ML Training Plan

## Selected baseline

The first production-oriented model will be based on LayoutLMv3 fine-tuned for business-document classification, token labeling, field extraction and line grouping.

We will not train a foundation model from scratch.

## Why LayoutLMv3

- combines text, visual information and document layout;
- learns semantic fields from OCR tokens and coordinates;
- supports controlled extraction with evidence;
- fits a free-GPU Kaggle experimentation workflow;
- keeps final JSON assembly and validation deterministic.

## Model responsibilities

The model learns:

- document-family classification;
- field and entity labels;
- issuer and receiver;
- identifiers and dates;
- line-item regions;
- tax and amount concepts;
- country-profile fields.

The model does not:

- invent missing values;
- calculate final totals;
- decide legal tax validity;
- generate the final JSON without validation.

## Training families

The dataset is organized by family:

- invoice;
- purchase-order;
- receipt;
- credit-note;
- debit-note;
- delivery-note.

Samples also contain profile, language, country and layout metadata.

## Training sample contract

Each sample contains:

- document image or page images;
- OCR tokens;
- token coordinates;
- family label;
- country/profile label;
- semantic field labels;
- line grouping;
- tax grouping;
- expected canonical annotation;
- license and provenance.

## Kaggle plan

Kaggle notebooks will provide:

- dataset version;
- preprocessing;
- training configuration;
- checkpoint artifact;
- validation metrics;
- error analysis;
- reproducible inference example.

Free GPU availability and quotas are platform-dependent; the training plan must support smaller experiments and resumeable checkpoints.

## Evaluation

Metrics are reported by family, field and document slice:

- exact and normalized match;
- precision, recall and F1;
- line-item accuracy;
- tax accuracy;
- total reconciliation rate;
- JSON validity rate;
- review-routing precision;
- latency and memory.

A single average score is not enough.

## Baselines

We may compare against OCR plus rules, a simple token classifier, LayoutLMv3 baseline and optional Donut research experiments. These are evaluation tracks, not architecture changes.

## Release gates

A checkpoint is not releasable only because F1 improved. It must also preserve schema validity, expose uncertainty, pass reconciliation tests, work on unseen layouts and comply with data and model licenses.
