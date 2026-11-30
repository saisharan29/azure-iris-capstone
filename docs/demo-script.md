# Demo video: maximum 5 minutes

Record the actual Azure system. A local demo is useful for rehearsal but does not prove Azure deployment.

| Time | Show | Explain |
|---|---|---|
| 0:00-0:30 | Architecture and team | One input file causes an event, queue message, inference and dashboard update. |
| 0:30-1:10 | Green CI, approved Deploy and /version | GitHub builds the image; managed-identity OIDC avoids stored Azure passwords. Show the deployed commit SHA. |
| 1:10-2:00 | Upload samples/setosa.json | Show the result in output/ and the dashboard within a minute. Explain cold-start variability honestly. |
| 2:00-2:30 | Upload samples/invalid.json | Open rejected/ and reason.json; invalid data never reaches inference. |
| 2:30-3:15 | Poison scenario evidence | Run infra/manage.py poison beforehand if necessary. Show the five attempts and inference-requests-poison. |
| 3:15-4:10 | Application Insights, 3 saved KQL queries, fired alert | Show actual telemetry and the received email; a scheduled alert can take over 15 minutes. |
| 4:10-4:40 | Replica count, budget and cost analysis | Show min replicas zero, actual scale-to-zero evidence, $25 budget and thresholds. |
| 4:40-5:00 | Repository and close | Show README, metrics, costs and time log. State cleanup is after the defence. |

Preparation: open each tab, use a unique upload filename, clear unrelated browser notifications, and avoid showing secrets. Capture alert/scale-down before recording; do not fabricate or imply instantaneous alert delivery. Record at readable resolution. Save video outside Git or upload as an accessible link with the submission.
