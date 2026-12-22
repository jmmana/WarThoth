# WarThoth Configuration Model

WarThoth configuration will be versioned and shared by folder mode, CLI, API and App through the Engine.

## Configuration areas

### Runtime

- local or service mode;
- worker count;
- temporary directory;
- retention policy;
- maximum file size;
- supported input formats.

### Processing

- OCR provider;
- language hints;
- page limits;
- image quality policy;
- automatic or explicit document family;
- selected JSON profile;
- model checkpoint;
- confidence thresholds.

### Validation

- required fields by family;
- rounding tolerance;
- tax reconciliation;
- line extension checks;
- review-routing thresholds;
- unknown-field policy.

### Output

- JSON profile and version;
- output directory;
- evidence inclusion;
- annotated-preview inclusion;
- raw OCR retention;
- validation report format.

### Security

- local-only mode;
- authentication;
- rate limits;
- log redaction;
- document retention;
- result access policy.

## Configuration rule

One configuration must produce the same Engine behavior regardless of whether the document arrived through a folder, CLI, API or App.