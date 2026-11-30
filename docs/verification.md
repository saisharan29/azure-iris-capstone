# Verification record

We checked the system on 30 November 2026 in Azure for Students, Spain Central. Screenshots are actual captures; JSON files are selected outputs from the authenticated Azure CLI or the live public API. Times in JSON are UTC.

| Check | Observed result | Evidence |
|---|---|---|
| Model | Accuracy 0.9333 and macro-F1 0.9333 on 30 held-out rows | model/metrics.json |
| Baseline | Accuracy 0.3333, macro-F1 0.1667 on the same split | model/metrics.json |
| Automated tests | 25 passed; Ruff and JavaScript syntax checks passed | CI workflow; local Python 3.11 and CI Python 3.12 |
| Container | Initial CI image 219,537,546 bytes; non-root UID 10001; health/predict smoke checks passed | GitHub CI |
| Image publishing | Version and SHA tags; anonymous GHCR pull verified | Public GHCR package |
| Approved OIDC deployment | Successful repeat run 46509640394; Verify version passed for commit 50ebb00ce0218a43300f7b0c243e59e83c7f12ff | [Actions run](https://github.com/saisharan29/azure-iris-capstone/actions/runs/46509640394); github-deploy.jpg preserves the earlier run |
| Cosmos | Free Tier enabled, 400 shared RU/s, /fileName | foundation.json |
| Function runtime | Python 3.12 Flex, 512 MB; dispatcher, worker, recent | runtime.json; functions-runtime.png |
| Valid upload | Output and Cosmos-backed recent endpoint reached in 18.68 seconds | cloud-verification.json; valid-result.png |
| Invalid upload | Negative feature rejected with saved validation reason | rejected-reason.json; rejected.png |
| Poison | Missing input produced five failed worker requests, then a poison-queue message | poison-five-attempts.png; poison.png; runtime.json |
| Dashboard | Four rows became five without clicking refresh; new file dashboard-auto-refresh-20261130.json | dashboard-azure.jpg; dashboard-results.jpg |
| Custom metrics | inference_count and model_latency_ms returned samples | custom-metrics.png; queries.json |
| KQL | Five unique inferences; five slowest files; real HTTP status counts | kql-inferences.png; kql-slowest.png; kql-http.png |
| Error alert | Fired at 19:34:53 UTC; action was not suppressed | alerts.json; alert-fired.png |
| Idle scaling | Actual replica list length reached 0 | replicas-zero.png |
| Log cap | 0.2 GB/day on the explicit project workspace | log-cap.png |
| Budget | EUR22 with actual-cost thresholds 20/50/80%; initial currentSpend EUR0 | budget.png; not a final cost reading |

Our first complete timing test used commit bcf5ce9, before the dashboard hostname correction. A later successful deployment used 6dfa961, and repeat deployment 46509640394 used 50ebb00. Screenshots preserve the runs that produced the evidence; subsequent documentation commits do not change those historical results. The latest exact-commit build/deployment is visible in Actions.

During preparation of the edited video, video-demo-20261130-2149.json appeared automatically as the sixth dashboard row. Its output JSON showed setosa, confidence 0.9808127381969142, model 1.0.0 and durationMs 4.408798000000047. The separate video-invalid-20261130-2150.json upload was rejected for a negative first feature. These later captures are included in the delivered video drafts; they are not replacements for the earlier 18.68-second timing measurement.

Both delivered drafts are 290-second H.264 MP4 files at 1920x1080 and 24 fps. One has captions; the requested alternate has no added captions, titles or audio. A full decode check passed. The drafts combine real captures and a timed dashboard excerpt, rather than a continuous screen recording. The team requested a new recording with its own narration afterwards, and postponed that recording.

## Problems we fixed

We corrected the GHCR source linkage, a dashboard JavaScript syntax error, the Container Apps probe patch, GitHub's immutable-ID OIDC subject, and the Flex hostname lookup. School device-code sign-in failed with 53003, so we used authenticated portal Cloud Shell. We explicitly installed the Log Analytics extension after an unattended command waited for an install prompt. We excluded empty inference IDs and non-HTTP code 0 from the relevant KQL summaries.

Owner access did not automatically grant Blob data access through `--auth-mode login`. Interactive evidence downloads used the owner's existing key-retrieval capability without displaying or saving the key. Function runtime connections use its managed identity. We did not add a new subscription or alter the school's access policy.

## Evidence still required from the team

- Replace the edited draft with the team's requested final screen recording, add real narration, and present the defence.
- Confirm real student work durations and teammates' actual sessions.
- Read D15 Cost Analysis filtered on projet=dscc, then explain the gap in the same currency.
- After the defence, delete the project group and capture group absence and the remaining group list.
- If showing the notification email, verify its receipt in the team's inbox. A fired alert and configured email action are already evidenced; inbox receipt is not claimed.

The 18.68-second measurement is one observed run, not a latency guarantee. Scale-to-zero cold starts and telemetry ingestion delays can vary. Budget alerts do not enforce a hard spending limit. We do not claim a final grade.
