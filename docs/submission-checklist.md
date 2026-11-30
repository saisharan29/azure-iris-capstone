# Requirement checklist

Checked against sections 4.1–4.7 and 9 of the supplied PDF. **Done** means we have evidence; **Not done** means a required action or live check remains. Code existing in the repository does not prove that a cloud service works.

## 4.1 Dataset and model

| Requirement | Status | Evidence |
|---|---|---|
| Open dataset <=50 MB, licence cited | Done | UCI Iris, CC BY 4.0, README |
| Pinned dependencies, fixed seed, separate test set | Done | model/requirements.txt, train.py; seed 42, stratified 120/30 |
| Two test metrics compared with naive baseline | Done | model/metrics.json: accuracy and macro-F1 |
| Semantic model version, <100 MB, CPU inference <1 s | Done | model-1.0.0.joblib, 1,668 bytes; measured local latency |
| README dataset, task, metrics, model version | Done | README dataset section |

## 4.2 Containerised API

| Requirement | Status | Evidence |
|---|---|---|
| Python 3.12 FastAPI/Pydantic, four endpoints | Done | api/main.py, CI uses Python 3.12 |
| Success, invalid input and missing body tests | Done | API pytest suite; 25 total tests pass |
| Multi-stage slim image, non-root, <500 MB, healthcheck | Done | Dockerfile and green CI smoke/size checks |
| GHCR version and SHA tags, built in Actions | Done | Public GHCR image; successful CI |
| Container Apps 0.25 CPU/0.5 GiB, 0–2 replicas, probes | Not done | Setup code ready; Azure verification pending |
| Azure Monitor OpenTelemetry | Not done | Code present; cloud export not verified |
| Public curl prediction and screenshot of zero replicas | Not done | Requires live API |

## 4.3 Event-driven pipeline

| Requirement | Status | Evidence |
|---|---|---|
| One Python 3.12 Flex app, 512 MB, three functions | Not done | Code ready; deployment pending |
| Event Grid BlobCreated and input prefix filter | Not done | finalize command ready; endpoint must exist first |
| Dispatcher extension, size, schema validation; rejection reason | Not done | Local tests pass; cloud rejection not demonstrated |
| Queue includes blob name, ETag, size, timestamp | Not done | Local tests/code verified; cloud delivery pending |
| Idempotent worker, reused HTTP client, timeout, output + metadata | Not done | Local failure-recovery tests pass; live persistence pending |
| Five retries then inference-requests-poison | Not done | host.json verified; live poison evidence pending |
| No repository credentials; identity-based connections | Not done | No committed credentials found in review; runtime roles pending |
| Valid result <1 minute, invalid and poison shown in video | Not done | Live checks and user recording required |

## 4.4 Persistence and dashboard

| Requirement | Status | Evidence |
|---|---|---|
| Cosmos Free Tier, 400 shared RU/s, /fileName; Table allowed fallback | Not done | Cosmos provisioning requested; success not yet verified |
| recent returns last 20; CORS limited to site | Not done | Code/tests ready; cloud checks pending |
| Blob $web HTML/JS, table and Chart.js, 30-second refresh | Not done | Local dashboard verified; hosting pending |
| New upload appears without manual action | Not done | Live browser verification pending |

## 4.5 Observability

| Requirement | Status | Evidence |
|---|---|---|
| One explicit workspace + Insights in group; 0.2 GB/day cap | Not done | Provisioning pending |
| Two custom metrics in Azure | Not done | Counters/histograms implemented; ingestion unverified |
| Error-rate alert with email action group | Not done | Setup script ready |
| Alert deliberately fired at least once | Not done | Real poison scenario required |
| Three README KQL queries with results and screenshots | Not done | Queries written; execution pending |

## 4.6 CI/CD and security

| Requirement | Status | Evidence |
|---|---|---|
| Push/PR CI lint, pytest, build and GHCR publish | Done | Green GitHub Actions CI |
| OIDC managed identity with Contributor only on group | Not done | Approved; provisioning pending |
| GitHub secrets limited to three OIDC identifiers | Not done | Workflow corrected; identifiers not yet configured |
| Public repo, production environment, required reviewer | Done | GitHub environment configured, main only |
| Owner assigns Function data roles | Not done | Approved bootstrap step pending |
| Main commit updates production /version | Not done | Deploy workflow has not yet run successfully |

## 4.7 Costs and cleanup

| Requirement | Status | Evidence |
|---|---|---|
| Student offer only, one rg-projet-iris-ece group | Done | Offer guard passed; group create succeeded |
| projet=dscc and equipe=iris-ece tags | Not done | Group creation includes tags; complete inventory check pending |
| US$25 envelope with 20/50/80% alerts | Done | Budget create succeeded; EUR22 currency adaptation (~US$23.97); screenshot pending |
| Estimate, actual D15 cost and explained gap | Not done | Estimate prepared; future actual must be measured |
| Delete after defence, group exists=false, no leftovers | Not done | User must perform after defence; cleanup script ready |

## Deliverables

| Deliverable | Status | What remains |
|---|---|---|
| D1 repository | Not done | Code structure complete; live evidence incomplete |
| D2 README | Not done | Cloud screenshots and final observed outcomes |
| D3 one-page cost report | Not done | D15 actual, explained gap, deletion proof |
| D4 time log | Not done | Confirm actual durations and teammates’ sessions |
| D5 <=5 minute video | Not done | User recording; docs/demo-script.md prepared |
| D6 defence 10+5 minutes | Not done | Team rehearsal/presentation; docs/defence-notes.md prepared |

We do not claim a final grade or completion until these checks are supported by evidence. Future-day costs and post-defence deletion cannot be completed ahead of those dates.
