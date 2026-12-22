# WarThoth Engine

The Engine is the shared processing core for folder mode, CLI, API and App.

It will own document ingestion, classification, OCR orchestration, model inference, profile selection, canonical assembly, evidence, validation and review state.

No interface may duplicate extraction logic.

Planned outputs:

- canonical document result;
- selected family or business JSON profile;
- evidence and confidence;
- validation report;
- processing metadata;
- review decision.

Implementation is intentionally deferred to the Engine epic.