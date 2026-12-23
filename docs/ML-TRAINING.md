# WarThoth model training plan

**Proposed experiment.** Train a compact, specialized document model that can run locally without teacher models or paid inference services. [Own-model experiment](https://github.com/jmmana/WarThoth/issues/22) · [Study protocol](../research/README.md) · [Candidate matrix](../research/MODELS.md)

**Status.** v0.1 and v0.2 are LoRA fine-tunes of GLM-OCR and v0.3 is in training. [Contents of each version (Spanish)](VERSIONS.md). The base was chosen before the comparison between candidates was finished, so that comparison is still open.

The first [WarThoth family](../model/README.md) pilot targets the 0.9B size class. Confirm its actual size before naming a release. Keep Nano, 2B and 4B as future options. Each needs its own evidence of a benefit over the reference configuration.

## Choose a base and teachers independently

Select a trainable base on the development set. Evaluate extraction quality on unseen layouts, training feasibility, local memory, evidence recovery and licensing for intended use and distribution. Choose teachers for the distinct errors they can correct. The initial [LayoutLMv3 proposal](https://huggingface.co/microsoft/layoutlmv3-base/blob/main/README.md) carries CC BY-NC-SA 4.0 and is excluded from the commercial candidate pool under those terms.

Start with invoices. Extend the model to purchase orders and other families with separate labels and tests. Keep the versioned [document contract](DOCUMENT-MODEL.md) independent of the underlying architecture.

## Prepare training examples

1. Determine permitted uses for each source and each model output. Keep the public and restricted tracks separate from the outset. Follow [data governance](DATASET-GOVERNANCE.md).
2. Split original documents by related files, issuers and layouts before any augmentation or teacher annotation. Keep the test reference independent.
3. For each training example retain pages, family, language, jurisdiction, source rights, visible spans or boxes, normalized fields, row membership and tax scope. Include OCR tokens and positions for models that consume them.
4. When paired XML is available, check document identity and mark which fields are actually visible. Use only visible targets for image extraction. Keep source values separate from derived totals.
5. Collect teacher suggestions only on eligible training data. Check conflicting predictions, sample agreements and record provenance per label. Exclude uncertain fields from supervision. Never use teacher agreement alone as a test label.

Follow the [training plan for documents with and without XML](../research/README.md#entrenamiento-con-y-sin-xml). A ZIP may contain unmatched pages or multiple documents. Keep usable photos and scans even when XML is missing. Track issued and received copies as one transaction. Sample across issuers, countries, languages and capture conditions. Use verified labels and reviewed teacher suggestions for training. Evaluate on independently annotated real photos as well as clean pages.

## Train and measure

Compare the same base unchanged, fine-tuned on verified labels, and fine-tuned with additional reviewed multi-teacher examples. Start with [LoRA](https://arxiv.org/abs/2106.09685) if the selected architecture supports it. Track matched data sizes and compute budgets, and remove teachers individually to isolate their contribution. If a distillation objective is used, specify its targets and loss separately from supervised fine-tuning.

Evaluate the resulting student locally with no teacher calls. Report field accuracy, complete rows, tax grouping, unsupported values, accepted-document errors, coverage, memory and latency against the strongest single configuration and a multi-model reference. The Engine validates types, evidence and arithmetic. An extracted fiscal identifier does not establish legal validity.

## Kaggle and reproducibility

Use [Kaggle](../kaggle/README.md) only for the open experiment. Log exact weights, licenses, data revisions, split procedure, environment, GPU, precision, batch size, input limits, seed, recovery point and metrics. Start with a short feasibility run. Record resource limits and incomplete trials. Results from private environments remain separate.

## Release

Complete the [model card](MODEL-CARD.md), [dataset card](DATASET-CARD.md) and [benchmark record](BENCHMARK.md). Verify commercial use, attribution, publication rights and memorization risk for each artifact. For an adapter, identify the required base and revision. For merged weights, verify redistribution rights for the entire package. Reproduce the open experiment from permitted inputs alone.

The product name remains **WarThoth**. An optional size suffix such as `0.9B` describes about 900 million total model parameters. Set it only after verifying the trained architecture. Track release version, trainable parameters and quantization separately.
