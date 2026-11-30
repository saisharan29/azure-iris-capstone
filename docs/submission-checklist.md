# What to submit

| Deliverable | Prepared | Still needs real-world completion |
|---|---|---|
| D1 GitHub repository | New public repository, model, API, Functions, dashboard, infra and workflows | Live Azure deployment verified |
| D2 README | Architecture, metrics, instructions, messages, queries and restrictions | Actual region, cloud screenshots and encountered issues |
| D3 One-page cost report | Planning estimate and report template | D15 Cost Analysis and post-defence deletion evidence |
| D4 Time log | Team names and session table | Actual member sessions and totals |
| D5 Video <=5 minutes | Timed recording script | Record the actual deployed system |
| D6 Defence 10+5 minutes | Speaking plan and Q&A notes | Rehearse and present as a team |

This package is not evidence that Azure has been deployed. Do not submit pending fields as if completed. See evidence/README.md for the required captures.

## Grading map

| Area | Points | Implementation location |
|---|---:|---|
| Model and container API | 4 | model/, api/, CI image checks |
| Event-driven pipeline | 4 | functions/, infra/manage.py |
| Persistence and dashboard | 2 | azure_store.py, web/ |
| Observability | 3 | telemetry, alert provisioning, docs/observability.kql |
| CI/CD and security | 3 | .github/workflows/, managed identity setup |
| Costs and student compliance | 2 | budget, cap, cost report, cleanup |
| Documentation/demo/defence | 2 | README and docs/ |

Core total: 20. Bonuses are optional and have not been claimed. Penalties in the brief: committed secret -2; exceeding $25 -2; active resources 48 hours after defence -1.
