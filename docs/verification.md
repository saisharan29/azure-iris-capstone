# Verification record

Verified on 30 November 2026. These are engineering checks, not substitutes for Azure deployment evidence.

| Check | Result | Scope |
|---|---|---|
| Model training | Accuracy 0.9333; macro-F1 0.9333 | Held-out 30 rows, seed 42 |
| Naive baseline | Accuracy 0.3333; macro-F1 0.1667 | Same test rows |
| Local automated suite | 25 tests passed | API, dispatcher, rejection, idempotence, retry config, recent endpoint and alert trace |
| Ruff | Passed | Original Python sources |
| JavaScript syntax | Passed | web/app.js |
| Local dashboard | Three real model predictions displayed; refresh works | Loopback demo, not Azure |
| GitHub Python 3.12 CI | Passed on commit a520b63512f24b21c4108d016fb57a36d807de75 | https://github.com/saisharan29/azure-iris-capstone/actions/runs/46489761297 |
| Container build | 219,537,546 bytes in the first CI build | Below 500 MB; non-root UID 10001 |
| Container smoke checks | /health and /predict passed in CI | Docker on GitHub runner |
| GHCR publish | Version and commit SHA tags published | Public anonymous OCI manifest request returned HTTP 200 |
| Production approval | Required reviewer and main-only policy configured | GitHub environment, not yet deployed |
| PDF layout | All five pages visually reviewed; cost draft is one page | Submission guide, cost report, defence notes |

The initial image publication failed until OCI source metadata linked it to this repository. A dashboard script syntax error was repaired and the syntax check added to CI. The expanded tests caught a missing field in the test event fixture, which was corrected before the full suite passed. A separate plain error trace ensures the alert can query AppTraces even when exception details are exported to AppExceptions.

## Not yet verified

Azure account/region capacity; resource provisioning; deployed Function triggers and Cosmos/Table access; end-to-end cold-start time; actual retries/poison routing; cloud telemetry and fired alert; scale to zero; D15 costs and post-defence deletion. Azure CLI is installed in the task's work directory, but school sign-in is still required. No cloud success or final grade is claimed.

Tests on this computer used Python 3.11; GitHub CI uses the required Python 3.12. Final commit verification is visible in the repository's Actions tab. Third-party dependencies emit one local deprecation warning; no application test failed in the recorded pass.
