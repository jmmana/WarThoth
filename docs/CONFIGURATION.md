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

## Deployment and scope

Choose a local or organization destination explicitly. Security policy constrains every override. Apply runtime defaults, workspace, folder and explicit request options in that order, then validate and freeze the effective settings for the job. Reject incompatible profiles or requested overrides outside the caller's permissions.

- Local mode defaults to private processing, disabled telemetry, disabled correction reuse and no remote fallback. Isolated mode also disables network checks.
- The [model manager](components/MODELS.md) pins an approved artifact revision and its dependencies. A switch affects new jobs only.
- Enterprise mode records endpoint, workspace, permitted profiles, retention, quotas and allowed notification destinations. Store credentials separately from exportable settings.
- [Review](../app/README.md) and automatic delivery are separate policies. Record the decision, exact revision and authorization for each export.

## Configuration rule

One configuration must produce the same Engine behavior regardless of whether the document arrived through a folder, CLI, API or App.