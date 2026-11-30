# Demo video: maximum 5 minutes

Record the actual Azure system. A local demo is useful for rehearsal but does not prove Azure deployment.

Current status: a 4:50 edited draft and a no-caption alternate have been prepared and delivered separately. The team requested a new real screen recording, with narration added afterwards, and postponed it. Use [the revised spoken guide](demo-spoken-script.txt) for that recording. The video itself stays outside Git.

The brief explicitly requires a demonstration video; it does not explicitly require narration or every member's voice in D5. Narration is the team's chosen presentation format. Each member presenting is explicitly required for D6.

| Time | Show | Explain |
|---|---|---|
| 0:00-0:30 | Architecture and team | One input file causes an event, queue message, inference and dashboard update. |
| 0:30-1:10 | Green CI, approved Deploy and /version | GitHub builds the image; managed-identity OIDC avoids stored Azure passwords. Show the deployed commit SHA. |
| 1:10-2:00 | Upload samples/setosa.json | Show the result in output/ and the dashboard within a minute. Explain cold-start variability honestly. |
| 2:00-2:30 | Upload samples/invalid.json | Open rejected/ and reason.json; invalid data never reaches inference. |
| 2:30-3:15 | Poison scenario evidence | Run infra/manage.py poison beforehand if necessary. Show the five attempts and inference-requests-poison. |
| 3:15-4:10 | Application Insights, 3 saved KQL queries, fired alert | Show actual telemetry and the fired alert; show the email only after confirming receipt. Scheduled evaluation can take over 15 minutes. |
| 4:10-4:40 | Replica count, budget and cost analysis | Show min replicas zero, actual scale-to-zero evidence, EUR22 budget (below the US$25 envelope) and thresholds. |
| 4:40-5:00 | Repository and close | Show README, metrics, costs and time log. State cleanup is after the defence. |

Preparation: open each tab, use a unique upload filename, clear unrelated browser notifications, and avoid showing secrets. Capture alert/scale-down before recording; do not fabricate or imply instantaneous alert delivery. Record at readable resolution. Save video outside Git or upload as an accessible link with the submission.

## Short narration

0:00: “We built an event-driven Iris classifier. A file upload starts the pipeline, and a queue separates validation from inference.”

0:30: “We build and test in GitHub Actions, publish to GHCR, and deploy with a managed identity through OIDC. This version endpoint identifies the commit that is running.”

1:10: “We upload four measurements. The dispatcher checks the file and sends a queue message. The worker calls the API, writes the full result to Blob Storage and saves metadata in Cosmos. The dashboard refreshes by itself.”

2:00: “This input is invalid. We keep it in rejected storage with the reason, so we can explain what happened.”

2:30: “For the failure test, we queued a missing file. The worker failed five times and the host moved the message to the poison queue. These are the recorded results of that test.”

3:15: “We use these queries to inspect inference counts, slow files and HTTP responses. The missing-file test also triggered this real alert. We waited for the scheduled evaluation before recording.”

4:10: “We chose Free Tier Cosmos, GHCR and scale-to-zero compute to keep costs low. Our EUR22 budget is below the US$25 project envelope at the recorded rate. Alerts warn us; they do not stop spending.”

4:40: “The repository includes the model, deployment steps and evidence. We will add the final-day cost measurement and delete the project group after the defence.”

Use these lines only alongside verified live evidence. If a check has not passed, explain that limitation instead of reading it as a success.
