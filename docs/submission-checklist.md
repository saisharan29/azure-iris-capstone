# Requirement checklist

Checked on 30 November 2026 against sections 4.1–4.7 and 9 of the supplied PDF. Screenshot links are indexed in [evidence/README.md](evidence/README.md). **Done** means we have evidence; **Not done** means a required action or live check remains. Code existing in the repository does not prove that a cloud service works.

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
| Container Apps 0.25 CPU/0.5 GiB, 0–2 replicas, probes | Done | controls.json; 0.25 CPU/0.5 GiB, min 0/max 2, health probes |
| Azure Monitor OpenTelemetry | Done | custom-metrics.png; AppMetrics contains inference_count and model_latency_ms |
| Public curl prediction and screenshot of zero replicas | Done | cloud-verification.json; api-predict.png; replicas-zero.png |

## 4.3 Event-driven pipeline

| Requirement | Status | Evidence |
|---|---|---|
| One Python 3.12 Flex app, 512 MB, three functions | Done | functions-runtime.png; runtime.json lists dispatcher, worker and recent |
| Event Grid BlobCreated and input prefix filter | Done | controls.json shows the actual event type, input prefix and dispatcher destination |
| Dispatcher extension, size, schema validation; rejection reason | Done | rejected.png and rejected-reason.json: negative measurement rejected |
| Queue includes blob name, ETag, size, timestamp | Done | function_app.py; live worker completion and poison-message body |
| Idempotent worker, reused HTTP client, timeout, output + metadata | Done | 25 passing tests; cloud-verification.json confirms output and recent Cosmos record |
| Five retries then inference-requests-poison | Done | poison-five-attempts.png (5 failures), poison.png (message in poison queue) |
| No repository credentials; identity-based connections | Done | Secret review; successful identity-based Function access to storage and Cosmos |
| Valid result <1 minute, invalid and poison shown in video | Not done | Cloud checks passed and a 4:50 edited draft exists; the team's requested final screen recording and narration are postponed |

## 4.4 Persistence and dashboard

| Requirement | Status | Evidence |
|---|---|---|
| Cosmos Free Tier, 400 shared RU/s, /fileName; Table allowed fallback | Done | foundation.json; Cosmos Free Tier true, 400 RU/s, /fileName |
| recent returns last 20; CORS limited to site | Done | runtime.json recent URL; controls.json site-only CORS; live dashboard and endpoint test |
| Blob $web HTML/JS, table and Chart.js, 30-second refresh | Done | dashboard-azure.jpg and dashboard-results.jpg from the public Azure site |
| New upload appears without manual action | Done | dashboard-auto-refresh-20261130.json appeared as the fifth row without manual refresh |

## 4.5 Observability

| Requirement | Status | Evidence |
|---|---|---|
| One explicit workspace + Insights in group; 0.2 GB/day cap | Done | foundation.json; log-cap.png shows 0.2 GB/day |
| Two custom metrics in Azure | Done | queries.json metrics; custom-metrics.png |
| Error-rate alert with email action group | Done | pipeline-errors and pipeline-email configured; alert-fired.png |
| Alert deliberately fired at least once | Done | alerts.json: Fired at 2026-11-30T19:34:53Z; email action not suppressed |
| Three README KQL queries with results and screenshots | Done | kql-inferences.png, kql-slowest.png, kql-http.png; queries.json |

## 4.6 CI/CD and security

| Requirement | Status | Evidence |
|---|---|---|
| Push/PR CI lint, pytest, build and GHCR publish | Done | Green GitHub Actions CI |
| OIDC managed identity with Contributor only on group | Done | controls.json lists only project-group Contributor; approved OIDC deploy run 46509640394 succeeded |
| GitHub secrets limited to three OIDC identifiers | Done | github-controls.json contains only AZURE_CLIENT_ID, AZURE_TENANT_ID, AZURE_SUBSCRIPTION_ID |
| Public repo, production environment, required reviewer | Done | GitHub environment configured, main only |
| Owner assigns Function data roles | Done | Owner-applied data roles; live Function storage and Cosmos operations succeeded |
| Main commit updates production /version | Done | Run 46509640394 deployed commit 50ebb00ce0218a43300f7b0c243e59e83c7f12ff and its Verify version step passed |

## 4.7 Costs and cleanup

| Requirement | Status | Evidence |
|---|---|---|
| Student offer only, one rg-projet-iris-ece group | Done | Offer guard passed; group create succeeded |
| projet=dscc and equipe=iris-ece tags | Done | foundation.json shows project group and resource tags |
| US$25 envelope with 20/50/80% alerts | Done | budget.png: EUR22, alerts 20/50/80%; conservative currency adaptation (~US$23.97) |
| Estimate, actual D15 cost and explained gap | Not done | Estimate prepared; future actual must be measured |
| Delete after defence, group exists=false, no leftovers | Not done | User must perform after defence; cleanup script ready |

## Deliverables

| Deliverable | Status | What remains |
|---|---|---|
| D1 repository | Done | Required folders, actual cloud evidence, cost draft and time-log template included |
| D2 README | Done | Architecture, live URLs, deployment steps, metrics, messages, KQL screenshots and observed restrictions |
| D3 one-page cost report | Not done | D15 actual, explained gap, deletion proof |
| D4 time log | Not done | Confirm actual durations and teammates’ sessions |
| D5 <=5 minute video | Not done | Two 4:50 edited drafts prepared, including no captions; final live recording and real narration postponed. docs/demo-spoken-script.txt is ready |
| D6 defence 10+5 minutes | Not done | Team rehearsal/presentation; docs/defence-notes.md prepared |

D1 and D2 are prepared. D3 and D4 have honest drafts, but cannot be submitted as final until the missing entries and evidence are added. Email action configuration and a fired alert are verified; inbox delivery has not been independently checked. Future-day costs and post-defence deletion cannot be completed ahead of those dates.
