# Security and Privacy Baseline

WarThoth processes financial and personal information.

## Requirements

- local processing is first-class;
- retention is configurable;
- logs avoid raw document content by default;
- temporary files are isolated and cleaned;
- API access control and rate limits are defined before production;
- extracted fields preserve audit evidence;
- secrets never enter the repository;
- the public playground accepts only fictional catalog entries and keeps sessions isolated.

## Threats

- malicious PDFs and images;
- prompt-like text embedded in documents;
- sensitive data in logs;
- unauthorized result access;
- cross-tenant leakage;
- unsafe downstream use of extracted values;
- poisoned or improperly licensed training data.

## Trust boundary

The document is untrusted input. OCR text and model predictions remain untrusted until schema validation, business rules and, where required, human review.

## Product boundaries

- [Desktop](../app/desktop/README.md) must run offline with installed resources. Model retrieval and document processing have separate permissions. Verify packages before activation and preserve a working revision.
- [Web](../app/web/README.md) and [REST](../api/README.md) enforce access per workspace, object and action. Test file previews, evidence and export independently.
- [MCP](components/MCP.md) limits the data exposed to the agent. [Webhooks](components/NOTIFICATIONS.md) deliver opaque event references only to approved destinations.
- [Corrections](components/CORRECTIONS.md) require separate authorization for reuse. Apply the [data policy](DATASET-GOVERNANCE.md) to weights, caches and derived labels.
- Record [acceptance evidence](ACCEPTANCE.md) with synthetic inputs. Include blocked actions, expired permissions and deletion after restoration.

## Security reporting

Sensitive vulnerabilities and document samples must be reported privately through the repository security channel once configured.
