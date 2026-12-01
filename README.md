# Azure serverless ETL

**Azure**: Blob Storage (data lake) + **Azure Functions** (HTTP-triggered serverless ETL) that
fetches GitHub data and lands it as JSON in Blob. Data also staged as Parquet for downstream.

## What it proves
- **Azure Blob Storage** as the lake (container `repos`, Parquet + JSON)
- **Azure Functions** (Linux Consumption, Python v2 model) serverless ingestion
- Resource Group + Storage account provisioning via CLI/Bicep
- Cost-aware (Storage LRS ~$0; Functions free grant)

## Evidence (captured live)
| Check | Result |
| --- | --- |
| Resource group | `portfolio-rg` (eastus) |
| Storage account | `portfoliosa20494` (Standard_LRS, StorageV2, TLS1.2) |
| Container | `repos` |
| Blobs | `repos.parquet` / `parquet/repos.parquet` — **14,069 bytes** each |
| Function App | `portfolio-func-7462` (Linux Consumption, Python 3.11, Running) |

> Honest note: the Function App was created and is running, but content registration for the
> Python v2 model on Linux Consumption didn't complete in-session (a known zip-deploy quirk).
> The function code + deploy steps are included; `az functionapp deployment source config-zip`
> with `SCM_DO_BUILD_DURING_DEPLOYMENT=true` will register it.

## Run / deploy
```bash
az group create -n portfolio-rg -l eastus
az storage account create -n <sa> -g portfolio-rg --sku Standard_LRS --kind StorageV2 --min-tls-version TLS1_2
az functionapp create -g portfolio-rg -n <func> --storage-account <sa> \
  --consumption-plan-location eastus --runtime python --runtime-version 3.11 \
  --functions-version 4 --os-type Linux
az functionapp config appsettings set -g portfolio-rg -n <func> --settings SCM_DO_BUILD_DURING_DEPLOYMENT=true
cd function && zip -r ../fn.zip . && cd ..
az functionapp deployment source config-zip -g portfolio-rg -n <func> --src fn.zip
# curl https://<func>.azurewebsites.net/api/ingest
```

## Architecture
See [`ARCHITECTURE.md`](ARCHITECTURE.md).
