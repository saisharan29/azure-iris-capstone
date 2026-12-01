# Iris: event-driven ML on Azure

[![CI](https://github.com/saisharan29/azure-iris-capstone/actions/workflows/ci.yml/badge.svg)](https://github.com/saisharan29/azure-iris-capstone/actions/workflows/ci.yml)

ECE Paris · Distributed Systems and AI · Capstone 2026–2027.

**Team:** Ashwini Pillanna, Patel Ayushiben Vijaybhai, Sai sharan Kolluru.

We built a pipeline that predicts an Iris species from four measurements in a JSON file. We validate each uploaded file, send it through a queue, call our FastAPI model, save the result and display it in a dashboard. We kept this capstone separate from our earlier `iris-api-lab5` repository because this assignment uses Functions and Container Apps.

**Status on 30 November 2026:** deployed and tested on Azure for Students in Spain Central. A valid upload reached output storage and Cosmos in **18.68 seconds**. Invalid input was rejected, a missing-file message failed five times and reached the poison queue, the alert fired, and the API returned to zero replicas. The live dashboard picked up a new result on its 30-second timer.

- [Live dashboard](https://stiris84e566a3.z43.web.core.windows.net/)
- [API documentation](https://api-iris-84e566a3.purplemeadow-c69e1809.spaincentral.azurecontainerapps.io/docs)
- [Recent results](https://func-iris-84e566a3.azurewebsites.net/api/recent)
- [Every requirement and its status](docs/submission-checklist.md)

We prepared a 4:50 edited video draft and a version without captions. The team has chosen to replace that draft with a real screen recording and add its own narration afterwards; that recording is postponed. The defence, confirmed student time entries, D15 cost reading and post-defence deletion remain open. See the [current handover](docs/handover.md) and [spoken demo guide](docs/demo-spoken-script.txt).

![Live Azure dashboard with five results](docs/screenshots/dashboard-results.jpg)

## Architecture

```mermaid
flowchart LR
  B[Blob input] --> E[Event Grid]
  E --> D[Dispatcher Function]
  D -->|invalid| R[rejected + reason]
  D -->|valid| Q[inference-requests]
  Q --> W[Worker Function]
  W --> A[FastAPI / Container Apps]
  W --> O[output JSON]
  W --> C[Cosmos DB or Table Storage]
  W -->|5 failures| P[poison queue]
  C --> H[Recent HTTP Function]
  H --> S[Static dashboard / 30s refresh]
  A -. metrics .-> I[Application Insights]
  W -. logs .-> I
  I --> L[Error alert / email]
```

The three Functions share one Python 3.12 Flex Consumption app with 512 MB instances. Container Apps uses 0.25 vCPU, 0.5 GiB and 0–2 replicas. One explicitly provisioned Log Analytics workspace has a 0.2 GB/day cap. Blob storage is Standard LRS with versioning enabled. Cosmos has Free Tier and a database with 400 shared RU/s; Table Storage is an explicit fallback if capacity or existing Free Tier use prevents Cosmos.

## Dataset and model

[UCI Iris](https://archive.ics.uci.edu/dataset/53/iris), Fisher (1936), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The data is bundled with scikit-learn, so training needs no cloud compute. Cite the UCI dataset and retain attribution when distributing derivatives. Its 150 rows and four numeric features are well below the 50 MB limit. Feature order: sepal length, sepal width, petal length, petal width, all in cm. Targets: setosa, versicolor, virginica.

We chose Iris because it is small, openly licensed and fast enough for CPU inference. This let us spend our time on the distributed pipeline. We used a stratified 80/20 split (120 train, 30 test), seed 42, standardisation fitted only on training data and logistic regression. We compared it with a most-frequent-class baseline. We did not tune on the test set. With only 30 test examples, the scores are useful for this demonstration but do not establish broad real-world accuracy.

| Held-out metric | Logistic regression | Naive baseline |
|---|---:|---:|
| Accuracy | 0.9333 | 0.3333 |
| Macro-F1 | 0.9333 | 0.1667 |

Artifact: `model/model-1.0.0.joblib`, 1,668 bytes in the initial local build. Model-only p95 CPU latency in that run: about 0.89 ms (100 single-row calls; hardware-dependent, not end-to-end cloud latency). Exact run measurements and split indices are in [metrics.json](model/metrics.json). Retraining may update latency. Never load a model supplied by an untrusted user: joblib is executable serialization.

## Run locally

Install Python 3.12 (the required deployment runtime), Git and optionally Docker. From the repository:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements-dev.txt
python model/train.py
ruff check .
node --check web/app.js
pytest -q
python scripts/local_demo.py
```

Open http://127.0.0.1:8080. The local demo runs real predictions, duplicate-message handling and rejection validation, using local files. It does **not** emulate Event Grid, Functions retry delivery, managed identity or Azure monitoring. Files are under ignored `.local/`.

Run the API separately:

```bash
uvicorn api.main:app --host 127.0.0.1 --port 8000
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d '{"features":[5.1,3.5,1.4,0.2]}'
# PowerShell: curl.exe http://127.0.0.1:8000/predict -H "Content-Type: application/json" --data-binary @samples/setosa.json
docker build -f api/Dockerfile -t iris-api:1.0.0 .
docker run --rm -p 8000:8000 iris-api:1.0.0
```

Endpoints: `/health` includes load time; `/version` includes API/model/commit; `/predict` validates four finite positive measurements <=20 cm; `/metrics` returns process-local calls and average model latency. OpenTelemetry provides cross-process Azure metrics.

## Deploy step by step

1. Use the existing **Azure for Students** subscription, owned by the integration member. Do not upgrade to Pay-As-You-Go or add a new paid subscription. Install [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli) and GitHub CLI. Run `az login` and `gh auth login`; never put credentials in configuration files.
2. `az account list -o table` and select the student subscription. Copy `infra/config.example.json` to ignored `infra/config.json`. Fill subscription ID, a globally unique 6–10 character lowercase suffix, and an allowed region. Team label defaults to `iris-ece`. Alert email is prefilled from the team owner's instruction.
3. Run `python infra/manage.py preflight`. Inspect `az policy assignment list --disable-scope-strict-match` and `az functionapp list-flexconsumption-locations`. The region must be allowed by the subscription and offer Flex and Container Apps. Record the actual choice and justification below. Register providers if preflight indicates they are absent.
4. Ensure GitHub CI is green and the versioned GHCR image exists. **A public repository does not automatically make its GHCR package public.** In your GitHub profile → Packages → `azure-iris-capstone/api` → Package settings, set package visibility to public. Verify anonymous pull before Azure creation. Do not substitute a long-lived Azure password.
5. Configure GitHub environment `production` with a required reviewer and only branch `main`. The project owner can review the deployment; a teammate reviewer gives stronger separation. The provided workflow already references this environment.
6. Confirm `budget_amount` is 22 for our EUR subscription, then run `python infra/manage.py bootstrap` as subscription owner. This provisions our EUR22 budget first, then Cosmos (to test region capacity), storage, capped monitoring, Container Apps, Functions, managed identities, owner-applied roles and the error alert. The three OIDC identifiers are stored as GitHub **secrets**; resource names use repository variables. No Azure password or key is stored in GitHub. The command stops on any failed operation; inspect and resolve the error rather than repeatedly provisioning new resources.
7. In GitHub Actions run **Deploy** on main and approve the production environment. CI must have succeeded for that exact commit. The deploy job updates the immutable SHA-tagged image, remotely builds the Functions package, and uploads the dashboard. Contributor is scoped to the project group; it cannot assign roles. Dashboard upload uses a temporary in-memory account key retrieved with that role, masked in logs; no key is stored in GitHub or the repository. Functions use managed identity for blob/queue/database access.
8. Run `python infra/manage.py finalize` **after the Functions code exists**. It creates the filtered Event Grid subscription and uploads the model to `models/`. New resources/role assignments can need several minutes to propagate; do not bypass authentication if it is not immediate.
9. Run `python infra/manage.py demo`, open the printed static-site address, and capture valid/rejected results. Public API test: `curl -X POST https://<container-app-host>/predict -H "Content-Type: application/json" --data-binary @samples/setosa.json`. Use `curl.exe` on PowerShell.
10. Run `python infra/manage.py poison` once. Wait for five failures, inspect `inference-requests-poison`, then capture the fired alert and email. The alert runs every 15 minutes; allow ingestion/evaluation delay. Keep the system alive until the defence, then clean it up.

**Region decision:** we selected Spain Central after checking the actual subscription policy and Flex location list in Azure Cloud Shell on 30 November 2026. The policy allowed Spain Central, Belgium Central, Austria East, Denmark East and Norway East. Spain Central passed both checks, and Cosmos Free Tier, Container Apps and Functions were created successfully there. We keep project resources in this region, except the global email action group.

**Cloud Shell route:** our school blocked local Azure CLI device-code login with error 53003. The browser portal and its authenticated ephemeral Cloud Shell worked, so we used that supported route without copying tokens or changing school policy. In Cloud Shell we cloned this repository, ran `python infra/cloudshell.py --region spaincentral`, then `env PROJECT_BUDGET_AMOUNT=22 SKIP_GITHUB_CONFIG=1 python infra/manage.py bootstrap`. We configure the identifiers from `infra/github-vars.json` using the local authenticated GitHub CLI.

**Currency:** Azure reports our subscription costs in EUR. We use a EUR22 project-group budget with 20/50/80% alerts, below the US$25 envelope at the ECB reference rate of 1 EUR = 1.0894 USD on 30 November 2026 (about US$23.97). This is a conservative currency adaptation, not a literal USD-denominated Azure budget. We still aim below US$5, check total project spending across November and December, and do not treat alerts as a cutoff. [ECB rate source](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.ff.html).

**OIDC subject:** our repository emits `repo:saisharan29@157909942/azure-iris-capstone@1478301170:environment:production`. The first deployment failed with 700213 because the reference subject omitted the immutable owner/repository IDs. We set the federated credential to the actual subject shown by the failed Azure login. This value is in `infra/config.example.json`; another repository must use its own exact subject. The reviewer gate remains enabled.

## Events, validation and retries

Example Event Grid event (identifiers below are illustrative):

```json
{"id":"example-event","eventType":"Microsoft.Storage.BlobCreated","subject":"/blobServices/default/containers/input/blobs/setosa.json","eventTime":"2026-11-30T12:00:00Z","dataVersion":"","data":{"url":"https://ACCOUNT.blob.core.windows.net/input/setosa.json","eTag":"0xEXAMPLE","contentLength":35}}
```

Queue message before base64 encoding:

```json
{"blobName":"setosa.json","etag":"0xEXAMPLE","size":35,"timestamp":"2026-11-30T12:00:00+00:00"}
```

The dispatcher requires `.json`, <=16 KiB, four finite measurements, and no unknown fields. It validates the event's storage host, reads the actual blob properties and downloads with an ETag condition. Invalid files are copied to `rejected/<id>/<name>` with `reason.json`. Input originals remain for traceability. Encoding is base64 at queue transport, matching `host.json`.

The worker reuses one HTTP client with a 50-second timeout (10 seconds to connect). The ID is SHA-256 of an unambiguous `[blobName, ETag]` encoding. It first checks an immutable output artifact. A create-only blob write selects one result if concurrent workers race; Cosmos upsert (or Table replace) uses that selected result. A database outage is repaired on retry without rerunning a completed inference. Processing remains **at least once**: concurrent invocations can call the API twice, but persist one result. Completion metrics count attempts; KQL deduplicates result IDs for unique counts.

If the input has been overwritten, ETag reads fail rather than treating newer bytes as the old event. The old message can poison while a new BlobCreated event processes the new version. This is an explicit tradeoff; version-ID-based downloads would be an extension. No cross-service transaction is claimed.

## Monitoring

Use the Log Analytics workspace tables below, not the differently named Application Insights classic aliases. Full queries: [observability.kql](docs/observability.kql). Custom metrics include `inference_count` and `model_latency_ms` from the API, plus pipeline completion/errors. Avoid sampling away all small demo runs; keep the query time window broad enough for ingestion delay.

**Inferences per hour**
```kusto
AppTraces
| where Message == "inference_completed"
| extend inferenceId = tostring(Properties.inferenceId)
| where isnotempty(inferenceId)
| summarize UniqueInferences=dcount(inferenceId) by bin(TimeGenerated, 1h)
| render columnchart
```
![Actual Azure query result](docs/screenshots/kql-inferences.png)

**Five slowest files**
```kusto
AppTraces
| where Message == "inference_completed"
| extend File=tostring(Properties.fileName), DurationMs=todouble(Properties.durationMs)
| top 5 by DurationMs desc
| project TimeGenerated, File, DurationMs
```
![Actual Azure query result](docs/screenshots/kql-slowest.png)

**HTTP code distribution**
```kusto
AppRequests
| where toint(ResultCode) between (100 .. 599)
| summarize Requests=sum(ItemCount) by ResultCode
| order by Requests desc
```
![Actual Azure query result](docs/screenshots/kql-http.png)

The scheduled alert computes `pipeline_failed` events per minute over a 15-minute window. An error rate >0 notifies the team's email action group. A separate plain error trace is emitted because exception details can be exported to AppExceptions instead of AppTraces. Our deliberately missing-file queue message produced five failed worker requests. Azure recorded the alert as Fired at 19:34:53 UTC on 30 November. The email action group was configured and its action was not suppressed; inbox receipt has not been independently checked. See [fired alert](docs/screenshots/alert-fired.png), [retry count](docs/screenshots/poison-five-attempts.png) and [custom metrics](docs/screenshots/custom-metrics.png).

We chose public GHCR because GitHub Actions could build and publish our image without an Azure registry. Anonymous image access was checked. This avoids ACR charges and the student restriction on ACR Tasks. We chose Cosmos Free Tier because it fits the required metadata model. Creation succeeded with 400 shared RU/s, so we did not need the Table Storage fallback.

## Security and cost boundaries

- No committed passwords, storage keys, publish profiles or cloud connection strings. Runtime settings are configured by the owner; OIDC uses short-lived tokens.
- The GitHub identity has Contributor only on this project group. Function identity has the specific storage/data roles. The owner performs RBAC once.
- Anonymous `/api/recent` is intentional for this non-sensitive educational dataset. CORS is restricted to the dashboard origin, but is not authentication.
- The public prediction API has bounded input, but no user authentication/rate limiting. Limit public exposure to the demonstration; an internet-facing production system needs ingress controls and abuse protection.
- Budget alerts at 20/50/80% are notifications, not a hard cap. Review accumulated spend, including any consumption already using shared free grants. Respect the $25 project total even if the project spans two budget months.
- Daily ingestion cap is a safeguard, not guaranteed maximum billing. Application Insights may stop ingesting when capped. Verify that only the explicitly created workspace exists.

## Student subscription restrictions

| Issue or constraint | What we observed | What we did |
|---|---|---|
| Allowed-region policy | Spain Central was in the actual allowed list and Flex list | We used this one region and successfully created Cosmos first |
| School Conditional Access | Local Azure CLI device flow returned 53003 | We used authenticated portal Cloud Shell without exporting tokens or changing policy |
| OIDC subject mismatch | Azure login returned 700213 | We matched the actual GitHub subject including immutable IDs |
| Container Apps API versions | A full template patch included unsupported scale fields | We patched only the containers/probes and kept the existing scale configuration |
| Flex hostname response | The CLI top-level hostname query returned empty, so the first dashboard config was wrong | We read `properties.defaultHostName` through ARM and added an empty-value guard |
| Owner versus data-plane permissions | Owner could manage storage, but an interactive `--auth-mode login` blob download was refused | CLI evidence collection used the owner's existing key-retrieval right; runtime Functions use managed identity data roles |
| Contributor cannot assign roles | The deploy identity has only group-scoped Contributor | The subscription owner applied Function data roles once |
| No ACR / unnecessary compute | We needed only a small CPU image | GitHub built it and public GHCR served it; no ACR, VM, AKS or GPU was created |
| Cosmos Free Tier / capacity | Free Tier creation succeeded at 400 shared RU/s | We kept Cosmos; Table Storage was not used |
| Public repository approvals | Production required-reviewer support worked | We kept the public repo, main-only production environment and approval gate |
| Query output included host-only records | One empty inference ID and non-HTTP code 0 appeared | We excluded empty IDs from unique counts and limited HTTP codes to 100-599 |
| CLI query extension | An unattended extension install waited for input | We installed the official Log Analytics extension explicitly |
| Billing currency | Azure reports EUR | We created EUR22 with 20/50/80% alerts and documented conversion; the total limit stays US$25 |

We did not encounter Cosmos capacity refusal or Functions throttling. We do not present anticipated restrictions as errors that actually happened.

## Submission

1. This GitHub repository, including `model/`, `api/`, `functions/`, `web/`, `.github/workflows/`, `infra/`, `docs/`.
2. This README, completed with actual region justification and screenshots.
3. [One-page cost report](docs/cost-report.md): estimate, day-15 actual, explained gap, and deletion proof after defence.
4. [Actual time log](docs/time-log.md), one row per session and totals per member.
5. Real video <=5 minutes using [demo script](docs/demo-script.md).
6. 10-minute defence + 5-minute Q&A using [defence notes](docs/defence-notes.md).

After the defence: `python infra/manage.py cleanup`. It asks you to type the exact project resource-group name, deletes that group, prints `az group exists = false` and the group list. Save screenshots. Inspect any `DefaultResourceGroup-*` groups; delete only leftovers you can prove belong to this project, never another course. Do not run cleanup before the demo. Resources remaining 48 hours after defence incur the brief's penalty.

## Sources

- [UCI Iris / dataset and licence](https://archive.ics.uci.edu/dataset/53/iris)
- [Azure Functions GitHub deployment](https://learn.microsoft.com/azure/azure-functions/functions-how-to-github-actions)
- [Identity-based Functions connections](https://learn.microsoft.com/azure/azure-functions/manage-connections)
- [Azure budget templates](https://learn.microsoft.com/azure/cost-management-billing/costs/quick-create-budget-template)
- [Azure scheduled log alerts](https://learn.microsoft.com/azure/azure-monitor/alerts/alerts-create-log-alert-rule)
- [GHCR visibility and authentication](https://docs.github.com/packages/working-with-a-github-packages-registry/working-with-the-container-registry)
- Supplied ECE Paris project brief, November 2026, sections 4 and 9–10.

Chart.js 4.4.9 is vendored with its MIT licence. Project code is MIT; Iris data retains its own CC BY 4.0 terms. AI-assisted implementation: students must review, understand and accurately describe the work in their defence.
