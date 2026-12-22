# WarThoth Benchmark

WarThoth must be measured by document family and field, not only by one aggregate score.

## Required slices

- invoice;
- purchase order;
- receipt;
- credit note;
- debit note;
- delivery note;
- real versus synthetic;
- seen versus unseen supplier templates;
- country and language;
- clear versus low-quality image.

## Required metrics

- exact match;
- normalized exact match;
- precision, recall and F1;
- line-item accuracy;
- tax accuracy;
- total reconciliation rate;
- JSON validity rate;
- review-routing precision;
- processing latency;
- memory consumption.

## Release rule

A model release must publish its dataset version, checkpoint, configuration, metrics, limitations and error analysis. Improving average F1 alone is not sufficient.