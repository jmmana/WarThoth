# WarThoth Model Card

This document will be completed for every published checkpoint.

## Model identity

- model name:
- [family variant](../model/README.md) and intended workload:
- tested hardware, download size and peak runtime memory:
- reference configuration and measured trade-offs:
- version:
- base checkpoint:
- task:
- supported document families:
- supported languages:
- country/profile coverage:

## Hub release identity

Complete this section for the exact artifact under review. Follow the [release procedure](HUGGING-FACE.md).

- Hub owner, model ID, complete immutable revision and access conditions
- WarThoth source commit and signed release manifest link
- Full weights or adapter, required base ID and revision, processor and tokenizer dependencies
- Weight license, attribution, redistribution rights and release decision
- Verified file sizes, hardware, failed configurations and offline installation evidence
- Links to the benchmark runs and a synthetic input with its expected output

## Training data

- dataset version:
- licenses:
- synthetic versus real distribution:
- privacy treatment:
- known gaps:

## Evaluation

Metrics must be reported by document family, field, layout, language and country profile.

Required measurements:

- field extraction;
- line-item grouping;
- tax grouping;
- total reconciliation;
- JSON validity;
- review-routing precision;
- latency and memory.

## Limitations

The model must document what it cannot reliably extract and what requires human review.

## Safety and privacy

The model must not be used as legal or tax certification without independent validation.

## Provenance and evaluation record

Identify the base revision, student, teachers, permissions, adapter dependencies, total and trainable parameter counts, inference precision, inference path without teachers and release review. Link the [run IDs](../research/RESULTS.md) for every published measurement, including comparisons with the base, failures and regressions. State which results have been independently reproduced.
