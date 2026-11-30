# Cost report — draft until day-15 measurement

Team: Ashwini Pillanna, Ayushi, Sai sharan Kolluru. Project: Iris event-driven ML. Budget: $25 total of Azure for Students credit; target below $5. Integration subscription and region: pending authenticated selection.

| Service | 15-day planning allowance (USD) | Assumption |
|---|---:|---|
| Functions Flex, Container Apps, Event Grid | 0.50 | Small demo volume, scale to zero; account grants may vary |
| Blob / queues / static site / Table fallback | 0.20 | Small files and limited transactions |
| Cosmos DB Free Tier | 0.00 | Enabled on creation; 400 shared RU/s |
| Log Analytics / Application Insights | 0.50 | Low traffic, 0.2 GB/day cap, shared grant availability |
| Scheduled error alert | 0.50 | One rule evaluated every 15 minutes |
| Contingency | 1.30 | Cold starts, retries and grant variation |
| **Planning total** | **3.00** | **Estimate, not a quoted Azure price or measured bill** |

Validate the regional prices and free-grant eligibility in the Azure calculator before provisioning. Set the resource-group budget at $25 with 20%, 50%, 80% alerts; alerts do not stop resources. Tag the group `projet=dscc`, `equipe=iris-ece` and ensure resources inherit or carry the project tag for Cost Analysis filtering.

**Actual on D15:** not yet available. Record date, billing currency, scope and accumulated cost. Attach `docs/evidence/day15-cost.png`, filtered by `projet=dscc`. If actual is in EUR, compare in that currency or record the exchange-rate source/date; do not relabel EUR as USD.

**Gap:** actual minus the equivalent-currency estimate. Explain service-level differences, free-tier sharing, usage and alert costs. Do not enter a fabricated zero.

**Cleanup after defence:** attach `deleted.png` showing `az group exists` is false, and `no-leftovers.png` showing the group list. Remove only project-owned leftovers. Record deletion date and verify no project resources remain active after 48 hours.
