# WarThoth Canonical Document Model

## Purpose

This contract supports several business-document families while keeping shared concepts consistent.

It is inspired by common fiscal concepts used by DIAN and SAT. It is not an official DIAN or SAT schema and does not claim tax certification.

## Shared document envelope

Every result contains:

~~~text
document
classification
issuer
receiver
participants
references
header
lines
taxes
totals
payment
delivery
evidence
validation
processing
~~~

## Document classification

- family;
- subtype;
- country profile;
- output profile;
- schema version;
- source filename and hash;
- issue date;
- language;
- currency;
- page count.

## Shared parties

Each party may contain:

- legal name;
- commercial name;
- tax identifier;
- tax regime or responsibility;
- address;
- city and country;
- contact data;
- source evidence;
- confidence.

The model distinguishes issuer, receiver, buyer, supplier, payer and ship-to party when the document provides them.

## Header

Common header concepts include:

- document number;
- series and prefix;
- authorization or control identifier;
- issue date;
- due date;
- currency and exchange rate;
- payment method;
- payment terms;
- purchase-order reference;
- quotation reference;
- global discounts;
- global charges;
- subtotal.

## Details

Each line supports:

- line number;
- description;
- product or service code;
- quantity;
- unit of measure;
- unit price;
- gross amount;
- discount;
- charge;
- taxable base;
- line taxes;
- line total;
- requested or delivered quantity;
- evidence and confidence.

## Taxes

Taxes are explicitly separated into:

### Line taxes

Taxes belonging to a specific detail line.

### Header taxes

Taxes applied or summarized at document level, including withholding where applicable.

Every tax record may include:

- name;
- code;
- rate;
- taxable base;
- amount;
- withholding indicator;
- jurisdiction;
- evidence.

## Totals

Totals preserve both extracted and calculated values:

- extracted subtotal;
- calculated subtotal;
- extracted taxes;
- calculated taxes;
- extracted total;
- calculated total;
- rounding adjustment;
- difference;
- reconciliation status.

Possible statuses:

- matched;
- matched with rounding;
- difference detected;
- insufficient data.

## Family-specific sections

### Invoice

Adds invoice identity, fiscal authorization, due date, payment, taxes, totals and references.

### Purchase order

Adds buyer, supplier, order number, requested date, delivery location, contract/reference numbers, ordered lines, shipping terms, payment terms and order total.

### Receipt

Adds merchant, transaction time, payment instrument, cashier or terminal when present, purchased lines and paid total.

### Credit and debit note

Adds referenced document, adjustment reason, original invoice reference and adjusted line or tax amounts.

### Delivery note

Adds warehouse, ship-to party, delivered quantities, pending quantities, carrier, delivery date and goods receipt references.

## Country profiles

### Colombia DIAN-oriented profile

May recognize NIT, CUFE, authorization ranges, IVA, INC, retentions, document codes and electronic-invoice metadata when present.

### Mexico SAT-oriented profile

May recognize RFC, UUID, CFDI version, régimen fiscal, uso de CFDI, IVA, retenciones, forma de pago and método de pago when present.

Profiles map local concepts into the canonical model. Recognition is not legal validation.

## Multiple outputs from one document

One processed source can generate:

- canonical JSON;
- family JSON;
- accounting JSON;
- procurement JSON;
- country-profile JSON;
- evidence JSON.

The output profile is selected by the user or application and is always recorded in processing metadata.
