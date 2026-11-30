# Evidence checklist

Local screenshots and test results must be labelled local. Replace each pending item with a screenshot from the real Azure deployment; never use a mock image as proof.

| Evidence filename | Required content | Status |
|---|---|---|
| region-policy.png | Allowed region policy and selected Flex-compatible region | Pending Azure sign-in |
| api-predict.png | Public HTTPS prediction and /version | Pending deployment |
| replicas-zero.png | Actual replica count reaches zero after idle | Pending deployment |
| valid-result.png | Uploaded valid blob and output within one minute | Pending deployment |
| rejected.png | Invalid blob and rejection reason | Pending deployment |
| poison.png | Five failures then poison queue message | Pending deployment |
| dashboard-azure.png | Newly uploaded result automatically appears | Pending deployment |
| kql-inferences.png | Inferences/hour query with results | Pending deployment |
| kql-slowest.png | Five slowest files query with results | Pending deployment |
| kql-http.png | Response code distribution with results | Pending deployment |
| alert-fired.png | Fired alert and email notification | Pending deployment |
| budget.png | $25 budget; 20%, 50%, 80% alerts | Pending deployment |
| day15-cost.png | Cost Analysis filtered by projet=dscc | Pending day 15 |
| deleted.png | az group exists returns false | After defence |
| no-leftovers.png | Group list, no project-created DefaultResourceGroup leftovers | After defence |

Keep raw screenshots legible. Redact credentials, access tokens, and unnecessary personal data before public commit. Do not delete groups from unrelated courses.
