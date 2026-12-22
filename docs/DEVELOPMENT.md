# Development Policy

WarThoth is currently in planning and architecture.

## Delivery order

1. product and document contract;
2. JSON profiles;
3. dataset governance;
4. OCR contract;
5. candidate evaluation and WarThoth training, with documented controls;
6. Engine;
7. folder and CLI;
8. API;
9. App;
10. quality and public beta.

## Pull-request policy

- one coherent area per pull request;
- documentation and contracts before implementation;
- no private or unlicensed documents;
- every model change includes evaluation evidence;
- every profile change includes compatibility notes;
- every user-facing claim must be reproducible or marked as a target.

## Definition of done

A feature is not done until its contract, tests or evaluation evidence, documentation, privacy impact and release notes are addressed.

Document all test outcomes and skipped checks. Link each benchmark attempt to its versioned [run record](BENCHMARK-RUN.md), including interrupted runs. Follow [the benchmark standard](BENCHMARK.md) for reproducibility and disclosure.
