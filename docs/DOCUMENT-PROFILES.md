# WarThoth JSON Profile Strategy

> **Superseded for invoices.** Invoices and notes use [one format for every country](../schemas/invoice/README.md), with `country_fields` for what only one country uses. The profiles below are not implemented.

## Goal

WarThoth must support several JSON structures without creating separate extraction engines for every consumer.

## Profile layers

### Canonical profile

Neutral, complete and stable. It is the source of truth for other views.

### Family profiles

- invoice;
- purchase-order;
- receipt;
- credit-note;
- debit-note;
- delivery-note.

### Business profiles

- accounting;
- procurement;
- tax;
- payment;
- inventory;
- evidence.

### Country profiles

- CO-DIAN-oriented;
- MX-SAT-oriented;
- future jurisdictions.

## Profile rule

Profiles transform or select information from the canonical result. They must not re-read the document independently.

## Example

One invoice can produce:

~~~text
invoice.json       → document, parties, lines, taxes, totals, payment
accounting.json    → accounts, bases, taxes, posting hints
dian.json          → NIT, CUFE, authorization, IVA, retentions
evidence.json      → pages, boxes, OCR text, confidence, model version
~~~

## Versioning

Every profile must define:

- profile name;
- profile version;
- supported document families;
- required fields;
- optional fields;
- null and unknown behavior;
- validation rules;
- country and language assumptions;
- compatibility policy.

## Missing information

WarThoth must distinguish:

- absent: the field is not present;
- unreadable: the field appears but OCR/model confidence is insufficient;
- not applicable: the field does not apply to that family;
- not supported: the profile does not currently model it;
- inferred: a value was derived and must include derivation evidence.

## Custom profiles

The proposed [visual editor](components/EDITOR.md) lets authorized users map existing canonical values into versioned output profiles. Preserve source evidence, row membership, tax scope and validation. Re-projecting a compatible view must not trigger another model call.
