# Oral defence: 10 minutes + 5 minutes questions

0:00-1:00: introduce the problem and trace one file through the architecture.

1:00-3:00, Ashwini Pillanna: explain Iris, CC BY 4.0, four measurements, 120/30 stratified split, seed 42, train-only scaling, logistic regression and the majority-class baseline. Accuracy and macro-F1 measure different aspects; the small test set is a limitation. Probabilities are not guaranteed calibrated confidence.

3:00-6:00, Patel Ayushiben Vijaybhai: live valid upload and dashboard, invalid file rejection, poison queue. Explain at-least-once delivery. SHA-256(name, ETag) identifies a version. Conditional reads reject overwritten files. The first output write wins; retries repair metadata from that output. Concurrent retries may compute twice, but persist one result. Exactly-once execution is not claimed.

6:00-8:30, Sai sharan Kolluru: demonstrate CI and OIDC. Explain Contributor only on the group; the owner applies role assignments. One region, Flex 512 MB, Container Apps 0.25 vCPU/0.5 GiB and 0-2 replicas. Show custom metrics and the real fired alert.

8:30-10:00: costs and actual restrictions encountered, then cleanup plan. Use actual measured cloud results; do not present prepared templates as evidence.

## Questions to rehearse

- Why use a queue? It decouples event receipt from inference and supplies durable retry/back-pressure.
- What if the API times out? Raise the error; with maxDequeueCount=5, the message moves to the poison queue after five failed processing attempts.
- What if database storage fails? Keep the committed output; the next attempt reuses it and repairs metadata.
- What if the blob is overwritten? The ETag condition prevents predicting changed bytes as the original event. That event retries and may poison; the new version has its own event and ID.
- Is this exactly-once? No. Result persistence is idempotent; inference can execute twice during races.
- Why not AKS? It is forbidden by the brief and unnecessary for this small serverless workload.
- Why scale to zero? Idle compute cost falls, at the price of cold-start latency.
- Is CORS authentication? No. It limits browser origins only; the recent endpoint deliberately exposes non-sensitive Iris results.
- What is OIDC? GitHub exchanges a short-lived workload identity token for Azure access bound to the exact repo/environment subject.
- Does a budget stop costs? No. It sends alerts; daily monitoring and cleanup enforce the practical spending envelope.
- Why no bonus yet? First establish mandatory cloud evidence; optional bonuses must not jeopardize the $25 cap.

## Cross-topic practice

- Ashwini Pillanna answers a pipeline question: if Cosmos fails after the output blob is written, how does the retry avoid replacing the result?
- Patel Ayushiben Vijaybhai answers a security question: why can the GitHub identity deploy but not assign roles, and what does OIDC replace?
- Sai sharan Kolluru answers a model question: why fit the scaler only on training data, and why compare accuracy with macro-F1 and a baseline?

These speaking allocations are suggestions for rehearsal. Each member must review the code they explain; they are not claims about who completed the implementation.
