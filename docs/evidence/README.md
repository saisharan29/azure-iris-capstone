# Evidence index

We captured these files from the actual Azure deployment on 30 November 2026. CLI screenshots were taken in authenticated portal Cloud Shell. The dashboard and GitHub screenshots show their real public pages. JSON is selected, non-secret command output.

| Evidence | What it shows |
|---|---|
| [Foundation JSON](foundation.json) | Successful Cosmos Free Tier, 400 shared RU/s, /fileName and tagged resource inventory |
| [Azure controls](controls.json) / [GitHub controls](github-controls.json) | CPU/memory, probes, scale, CORS, Event Grid filters, log cap, group-only Contributor, OIDC subject, budget and reviewer |
| [Runtime JSON](runtime.json) | Three Functions, hosting settings, API/site URLs, output/rejection blobs and poison queue |
| [Timed cloud test](cloud-verification.json) / [screenshot](../screenshots/valid-result.png) | Valid upload to output and Cosmos-backed recent in 18.68 seconds |
| [Public prediction](../screenshots/api-predict.png) | Public HTTPS prediction and deployed version |
| [Zero replicas](../screenshots/replicas-zero.png) | Actual API replica count 0 after idle |
| [Rejection](../screenshots/rejected.png) / [reason JSON](rejected-reason.json) | Negative measurement rejected with a saved reason |
| [Poison queue](../screenshots/poison.png) / [five failures](../screenshots/poison-five-attempts.png) | Missing-file message and five failed worker requests |
| [Dashboard](../screenshots/dashboard-azure.jpg) / [result rows](../screenshots/dashboard-results.jpg) | Five real results after an automatic update |
| [Function configuration](../screenshots/functions-runtime.png) | Python 3.12, Flex, 512 MB |
| [Log cap](../screenshots/log-cap.png) | Explicit workspace capped at 0.2 GB/day |
| [Custom metrics](../screenshots/custom-metrics.png) | inference_count and model_latency_ms samples |
| [Inferences per hour](../screenshots/kql-inferences.png) | Five unique nonempty inference IDs |
| [Five slowest files](../screenshots/kql-slowest.png) | Measured model duration and file names |
| [HTTP codes](../screenshots/kql-http.png) / [raw queries](queries.json) | Actual HTTP statuses; host-only code 0 excluded |
| [Fired alert](../screenshots/alert-fired.png) / [raw alert](alerts.json) | pipeline-errors Fired at 19:34:53 UTC; action not suppressed |
| [Approved deployment](../screenshots/github-deploy.jpg) | Successful run 46496428120 on main |
| [Budget](../screenshots/budget.png) | EUR22 budget, thresholds 20/50/80%; initial spend EUR0 is not final cost |

## Still to capture

- `day15-cost.png`: D15 Cost Analysis filtered on `projet=dscc`, with the full project date range.
- `deleted.png`: after the defence, `az group exists` returns false.
- `no-leftovers.png`: post-cleanup group list; inspect only project-owned leftovers.
- Notification email if included in the demo: configured email action and fired alert are verified, but inbox receipt has not been independently checked.

Screenshots are historical snapshots, so their counts and commit IDs can differ from later deployments. We do not overwrite historical evidence with invented values. No credential, access token or connection-string value belongs in these files.
