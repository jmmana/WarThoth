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
- public demos use synthetic or de-identified data.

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

## Security reporting

Sensitive vulnerabilities and document samples must be reported privately through the repository security channel once configured.
