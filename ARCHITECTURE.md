# Architecture

```mermaid
flowchart LR
    URL[HTTP trigger<br/>/api/ingest] --> FN[Azure Function<br/>Python v2]
    FN -->|GitHub API| GH[api.github.com]
    FN -->|JSON| BLOB[(Blob Storage<br/>container repos)]
    PARQ[Parquet loader] --> BLOB
    BLOB --> DOWN[Downstream<br/>Synapse / Databricks / BI]
```

## Components
- **Resource Group** `portfolio-rg` (eastus).
- **Storage account** (StorageV2, LRS, TLS1.2) with container `repos`.
- **Function App** (Linux Consumption, Python 3.11): `/api/ingest` fetches GitHub repos and writes
  `github_ingest.json` to the `repos` container.

## Notes
- Blob Storage is the lake; Parquet files are staged for analytics engines (Synapse Serverless /
  Databricks) that can query external data.
- Cost: storage is KBs (~$0); Functions consumption plan has a free grant.
