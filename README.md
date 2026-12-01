# Iris: event-driven ML on Azure

[![CI](https://github.com/saisharan29/azure-iris-capstone/actions/workflows/ci.yml/badge.svg)](https://github.com/saisharan29/azure-iris-capstone/actions/workflows/ci.yml)

ECE Paris · Distributed Systems and AI · Capstone 2026–2027.

**Team:** Ashwini Pillanna, Patel Ayushiben Vijaybhai, Sai sharan Kolluru.

We built a pipeline that predicts an Iris species from four measurements in a JSON file. We validate each uploaded file, send it through a queue, call our FastAPI model, save the result and display it in a dashboard. We kept this capstone separate from our earlier `iris-api-lab5` repository because this assignment uses Functions and Container Apps.

**Status updated 1 December 2026:** deployed on Azure for Students in Spain Central. CI and deployment passed again on 1 December. In our end-to-end tests on 30 November, a valid upload reached output storage and Cosmos in **18.68 seconds**. Invalid input was rejected, a missing-file message failed five times and reached the poison queue, the alert fired, and the API returned to zero replicas. The live dashboard picked up a new result on its 30-second timer.

- [Live dashboard](https://stiris84e566a3.z43.web.core.windows.net/)
- [API documentation](https://api-iris-84e566a3.purplemeadow-c69e1809.spaincentral.azurecontainerapps.io/docs)
- [Recent results](https://func-iris-84e566a3.azurewebsites.net/api/recent)
- [Every requirement and its status](docs/submission-checklist.md)

Demo video: final recording pending.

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

The three Functions share one Python 3.12 Flex Consumption app with 512 MB instances. Container Apps uses 0.25 vCPU, 0.5 GiB and zero to two replicas. We created one Log Analytics workspace with a 0.2 GB/day cap. Blob storage is Standard LRS with versioning enabled. We use Cosmos Free Tier with 400 shared RU/s for the database. The code also supports Table Storage if Cosmos capacity is unavailable or the subscription already uses its Free Tier allowance elsewhere.

## Dataset and model

[UCI Iris](https://archive.ics.uci.edu/dataset/53/iris), Fisher (1936), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The data is bundled with scikit-learn, so training needs no cloud compute. Cite the UCI dataset and retain attribution when distributing derivatives. Its 150 rows and four numeric features are well below the 50 MB limit. Feature order: sepal length, sepal width, petal length, petal width, all in cm. Targets: setosa, versicolor, virginica.

We chose Iris because it is small, openly licensed and fast enough for CPU inference. This let us spend our time on the distributed pipeline. We used a stratified 80/20 split (120 train, 30 test), seed 42, standardisation fitted only on training data and logistic regression. We compared it with a most-frequent-class baseline. We did not tune on the test set. With only 30 test examples, the scores are useful for this demonstration but do not establish broad real-world accuracy.

| Held-out metric | Logistic regression | Naive baseline |
|---|---:|---:|
| Accuracy | 0.9333 | 0.3333 |
| Macro-F1 | 0.9333 | 0.1667 |

We saved the trained model as `model/model-1.0.0.joblib`, which was 1,668 bytes in the initial local build. We timed 100 single-row predictions locally. The p95 was about 0.89 ms, meaning roughly 95% of those calls finished within that time. This measures only the model on that machine; the full Azure pipeline takes longer. Exact measurements and the rows used for training and testing are in [metrics.json](model/metrics.json). Retraining may change the timings. We only load our own trusted model file because loading a joblib file can execute code.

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
2. `az account list -o table` and select the student subscription. Copy `infra/config.example.json` to ignored `infra/config.json`. Fill subscription ID, a globally unique 6–10 character lowercase suffix, and an allowed region. Team label defaults to `iris-ece`.
3. Run `python infra/manage.py preflight`. Inspect `az policy assignment list --disable-scope-strict-match` and `az functionapp list-flexconsumption-locations`. The region must be allowed by the subscription and offer Flex and Container Apps. Record the actual choice and justification below. Register providers if preflight indicates they are absent.
4. Ensure GitHub CI is green and the versioned GHCR image exists. CI publishes `ghcr.io/saisharan29/azure-iris-capstone/api` with both the `1.0.0` tag and the full commit SHA as a second tag. Deployment selects the SHA tag so we know which commit is running. **A public repository does not automatically make its GHCR package public.** In your GitHub profile → Packages → `azure-iris-capstone/api` → Package settings, set package visibility to public. Verify anonymous pull before Azure creation. Do not substitute a long-lived Azure password.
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

The dispatcher accepts `.json` files up to 16 KiB. Each file must contain four finite measurements greater than zero and at most 20 cm, with no extra fields. We check that the event points to our storage account, then read the file's actual size and ETag. The ETag lets us check that the file has not changed since the event was sent. Invalid files are copied to `rejected/<id>/<name>` with a `reason.json` file explaining the error. We keep the original input so we can inspect it later. The queue sends the JSON message using base64 encoding, as configured in `host.json`.

The worker calls the API through one reused HTTP client, with a 50-second timeout and 10 seconds allowed to connect. We give each file version an ID by hashing `[blobName, ETag]` with SHA-256. Before making a prediction, the worker checks whether that ID already has a result in `output/`. If it does, the worker reuses the saved result.

Two workers can receive the same message at the same time and both call the API. Only the first output write is accepted; both workers then use that saved result when writing to Cosmos. The Table Storage fallback follows the same rule. This gives us one stored result even if the prediction runs twice. If the database write fails after the output was saved, a retry copies the saved result into the database without calling the model again. The storage and database writes are separate, so they can be temporarily out of sync until a retry succeeds.

If a file is overwritten while its message is waiting, the worker's ETag check stops it from reading the new file as if it were the old one. The old message can reach the poison queue after five failed attempts. A new BlobCreated event starts processing the new version. We do not currently use Blob version IDs to download the older version.

## Monitoring

We send logs and metrics to Application Insights and query them in our Log Analytics workspace. The API records `inference_count` and `model_latency_ms`; the Functions also record completed processing attempts and errors. A retry can add another completion record for the same result, so the first query counts distinct result IDs. The full queries are in [observability.kql](docs/observability.kql).

Run these queries in the Log Analytics workspace, where the tables are named `AppTraces` and `AppRequests`. Logs can take time to appear, so choose a time range that includes the test. Sampling can hide records from a small demo run, so check that setting if expected records are missing.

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

Our alert checks `pipeline_failed` logs over a 15-minute window and calculates the number of failures per minute. A rate above zero triggers the team's email action group. We write a separate error log for this query because Azure can put exception details in `AppExceptions`, while the alert reads `AppTraces`.

To test it, we queued a message pointing to a missing file. The worker failed five times, and Azure recorded the alert as Fired at 19:34:53 UTC on 30 November. Azure showed that the email action was not suppressed. We have not yet checked whether the message arrived in the inbox. See the [fired alert](docs/screenshots/alert-fired.png), [five failed attempts](docs/screenshots/poison-five-attempts.png) and [custom metrics](docs/screenshots/custom-metrics.png).

We chose public GHCR because GitHub Actions could build and publish our image without an Azure registry. Anonymous image access was checked. This avoids ACR charges and the student restriction on ACR Tasks. We chose Cosmos Free Tier because it fits the required metadata model. Creation succeeded with 400 shared RU/s, so we did not need the Table Storage fallback.

## Security and cost boundaries

- We keep all Azure project resources in `rg-projet-iris-ece`, with the tags `projet=dscc` and `equipe=iris-ece`. Both group tags are recorded in our [Azure checks from 30 November](docs/evidence/foundation.json).
- We have not committed passwords, storage keys, publish profiles or connection strings. GitHub Actions signs in through OIDC using a short-lived token. The three Azure GitHub secrets hold only the client, tenant and subscription IDs. The owner configures the Azure runtime settings.
- The GitHub managed identity has Contributor access only to our project group. The Functions have separate permissions to read and write the storage and database data they need. The subscription owner sets up these roles once. Dashboard deployment briefly retrieves a storage key in memory and masks it in the logs; it does not save that key in GitHub or the repository.
- We allow `/api/recent` to be read without signing in because it contains only non-sensitive Iris results. CORS allows browser requests from our dashboard origin. It does not stop someone calling the endpoint directly.
- The prediction API checks the four measurement values, but has no user login or rate limit. We limit its public use to this demonstration with non-sensitive data. A production service would need access controls and protection against excessive requests.
- Our budget sends alerts at 20%, 50% and 80%. It does not stop resources or spending. We need to check the total cost across November and December and stay below US$25, including any usage that exceeds free allowances shared with other courses.
- We set the Log Analytics daily cap to 0.2 GB. Reaching it can stop new logs from appearing in Application Insights, and it does not guarantee a maximum bill. We also check that Azure has not created extra workspaces.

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
