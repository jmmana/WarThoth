# WarThoth Architecture

[Component specifications](COMPONENTS.md) · [Acceptance cases](ACCEPTANCE.md) · [Security](SECURITY.md)

## Product boundary

One [Engine](../engine/README.md) contract powers two deployment paths. The local path invokes a packaged runtime through a private process boundary. The team path uses the authenticated [API](../api/README.md) and workers. Each deployment processes documents within its own trust boundary.

~~~mermaid
flowchart TD
    D["Desktop or local CLI"] --> L["Local Engine"]
    M["Verified local weights"] --> L
    L --> R["Local review and export"]
    W["Web or remote client"] --> A["Authorized API"]
    A --> Q["Persistent work queue"]
    Q --> S["Server Engine"]
    S --> P["Tenant results and review"]
    P --> E["Authorized export and events"]
~~~

The diagram shows processing locations. Web accesses results through the API. CLI, SDKs, MCP and automation tools cannot bypass the selected deployment's access policy. Changing from local to remote requires explicit configuration and authorization. There is no automatic cloud fallback.

## Engine responsibilities

The Engine owns ingestion, page normalization, text or visual reading, classification, inference, canonical assembly, profile projection, confidence and arithmetic checks. See the [processing contract](../engine/README.md). The API, interfaces and workers coordinate operations. They never implement a second extraction or validation policy.

## Profile selection

Keep document family, jurisdiction, output profile and version independent. An invoice and a purchase order have different fields. Colombia and Mexico mappings are optional, scoped to jurisdiction. One canonical result may feed multiple [views](DOCUMENT-PROFILES.md) without rerunning inference. Record the model revision, schema, rules, active profile and source evidence for each delivery.

## Processing states

| Layer | States and transitions |
| --- | --- |
| Work item | `received`, `queued`, `processing` and `completed`. A failure records `failed` with stage and recovery policy. A confirmed cancellation records `cancelled`. A duplicate links to the original. |
| Extraction and validation | Track classification, `extracted` and checks separately. `validated` means the relevant checks passed. Inconsistencies remain visible with reasons. |
| Review | A policy can route a result to `needs_review`, accept it under an explicit automatic policy or require a person to record `approved`. Track whether a decision was human or automatic. A returned item stays in review. |
| Delivery | Record destination, exact revision, eligibility, delivery attempt and receipt. A later revision requires a new decision. A completed job can contain pending reviews and individual failures. |

Each operation has a stable reference. Each retry is traceable. Preserve immutable extracted evidence under the retention policy. Corrections create revisions and reprocessing creates a new linked execution. Resolve concurrent edits using the expected revision. An approval always identifies the exact revision and the actor.

## Deployment modes

- [Desktop](../app/desktop/README.md) packages its runtime and uses local storage. [CLI and folder mode](components/CLI.md) can run locally without an HTTP server.
- An embedded Python option is planned separately from the three [REST clients](components/SDK.md).
- [Web](../app/web/README.md) uses the configured organization service. [Enterprise deployment](components/DEPLOYMENT.md) separates API, storage and workers.
- The [model manager](components/MODELS.md) handles downloads and activation separately from document processing. An optional external runtime requires explicit compatibility testing.

## Design rules

Use versioned JSON and independent country profiles. Keep raw output, normalized values, calculated totals and human revisions distinct. Preserve line and header tax scope. Validate trust boundaries for files, outputs, credentials and agent requests. Apply [configuration](CONFIGURATION.md) consistently across deployments and record [evidence](BENCHMARK.md) for every test.
