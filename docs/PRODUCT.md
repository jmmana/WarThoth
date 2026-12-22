# WarThoth Product Definition

## Product statement

WarThoth is a local-first document intelligence platform that transforms business documents into validated, versioned JSON for automation.

## Primary user

An automation engineer, accountant, operations analyst or developer who receives documents and needs reliable data in an ERP, accounting system, Excel, Power BI, RPA workflow or database.

## Initial document families

The first public beta must support:

1. invoices;
2. purchase orders;
3. receipts;
4. credit notes;
5. debit notes;
6. delivery notes.

The architecture must allow new document families without changing the core Engine.

## Product surfaces

The [15 component specifications](COMPONENTS.md) cover local [Desktop](../app/desktop/README.md), shared [Web](../app/web/README.md) and programmable interfaces. Desktop targets Windows, macOS and Linux with a bundled runtime and offline model import. Web calls the selected organization server. The public playground uses controlled fictional examples. Mobile applications are outside this plan.

## Processing experience

A user chooses one of three modes:

- auto: WarThoth classifies the document and selects the best profile;
- explicit: the user requests invoice, purchase-order, receipt or another profile;
- batch: a folder or API job contains documents with a requested profile per item.

## Product promise

For every extracted value, WarThoth should answer:

1. What is the value?
2. Which JSON structure does it belong to?
3. Where did it come from in the document?
4. How confident is the system?
5. Did the document pass validation?

## Success criteria

- One Engine contract powers folder mode, CLI, API, Web and Desktop. Verify it with the [cross-channel acceptance cases](ACCEPTANCE.md).
- Every supported family has a documented JSON contract.
- A document can be processed into more than one compatible JSON view.
- Header taxes and line taxes are not confused.
- Totals are reconciled without overwriting extracted values.
- Low-confidence results are routed for review.
- Kaggle training and evaluation are reproducible.
- New profiles can be added through schemas and rules rather than rewriting the entire product.
