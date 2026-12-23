# WarThoth Schemas

| Schema | Use |
| --- | --- |
| [invoice v1.0](invoice/README.md) | What WarThoth returns for an invoice of any country |
| [invoice-extraction v0.1](invoice-extraction/README.md) | Internal contract: checks, evaluation and the v0.1 model |

This directory will contain the versioned contracts for:

- canonical documents;
- invoice;
- purchase order;
- receipt;
- credit note;
- debit note;
- delivery note;
- accounting;
- procurement;
- tax;
- evidence;
- country-oriented profiles.

Profiles must be derived from the canonical result and must document required, optional, unknown and unsupported fields.