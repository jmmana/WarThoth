# WarThoth Threat Model

## Assets

- original documents;
- extracted business and personal data;
- OCR text and coordinates;
- model outputs;
- human corrections;
- API credentials;
- training datasets and checkpoints.

## Threats

- malicious PDF or image payload;
- sensitive data written to logs;
- unauthorized result access;
- cross-tenant result leakage;
- unsafe downstream execution of extracted values;
- data poisoning;
- dataset license violation;
- prompt-like instructions embedded in a document;
- false confidence from a wrong extraction.

## Controls

- treat every document and OCR result as untrusted;
- validate schema before returning success;
- retain evidence and confidence;
- route uncertain results to human review;
- use local-first processing;
- redact logs by default;
- isolate tenants and jobs;
- record dataset and checkpoint provenance;
- never claim tax certification from extraction alone.

## Out of scope

WarThoth does not replace legal, accounting or tax review. It does not guarantee that a document is authentic or legally valid solely because the model extracted its fields.