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

## Hugging Face and offline distribution

**Planned settings.** This is the configuration contract for the [Hub distribution plan](HUGGING-FACE.md). No WarThoth model repository or revision has been configured. The README presentation workflow only generates visual assets.

| Setting | Meaning and safe behavior |
| --- | --- |
| Model source | Explicit choice of Hugging Face Hub, an approved internal mirror or a verified offline bundle. Never infer a destination from a filename. |
| Repository and revision | Exact owner/model identifier and complete Hub commit hash from the signed release manifest. Leave installation unavailable until both are verified for a Hub release. |
| Artifact inventory | Allowlisted paths, formats, sizes and checksums. An adapter also pins the exact compatible base. |
| Cache and active version | Separate location per model revision. Verify before activation and keep a known good version for rollback. Running jobs retain their original revision. |
| Network policy | No model request during local extraction. Isolated deployments import the complete bundle and disable network checks. Web uses the organization's model installation. |
| Credentials | Public ungated downloads should work anonymously. Gated downloads use user or server read access when authorized. Publishing credentials stay in a separate release environment. |

Before enabling a model, perform [A1, A2 and A9](ACCEPTANCE.md). Check missing dependencies, an unavailable revision, corrupted files and rollback. Confirm that the local extraction completes with outbound traffic blocked.

## Configuration rule

One configuration must produce the same Engine behavior regardless of whether the document arrived through a folder, CLI, API or App.