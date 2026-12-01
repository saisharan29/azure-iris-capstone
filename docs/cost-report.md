# Cost report — draft until day-15 measurement

Team: Ashwini Pillanna, Patel Ayushiben Vijaybhai, Sai sharan Kolluru. Project: Iris event-driven ML. Budget: $25 total of Azure for Students credit; target below $5. We use Sai sharan’s existing Azure for Students subscription and selected Spain Central after checking policy and Flex support.

| Service | 15-day planning allowance (USD) | Assumption |
|---|---:|---|
| Functions Flex, Container Apps, Event Grid | 0.50 | Small demo volume, scale to zero; account grants may vary |
| Blob / queues / static site / Table fallback | 0.20 | Small files and limited transactions |
| Cosmos DB Free Tier | 0.00 | Enabled on creation; 400 shared RU/s |
| Log Analytics / Application Insights | 0.50 | Low traffic, 0.2 GB/day cap, shared grant availability |
| Scheduled error alert | 0.50 | One rule evaluated every 15 minutes |
| Contingency | 1.30 | Cold starts, retries and grant variation |
| **Planning total** | **3.00** | **Estimate, not a quoted Azure price or measured bill** |

We set a EUR22 budget because this subscription bills in EUR, with alerts at 20%, 50% and 80%. At the ECB rate of 1.0894 USD/EUR on 30 November 2026, this is about US$23.97. We aim below US$5 and check cumulative spend across both months; alerts do not stop resources. Group and resources use `projet=dscc`, `equipe=iris-ece`. The subscription’s pre-existing November cost of EUR19.99 includes other labs and is not our project cost. Remaining student credit has not been measured.

The initial group-budget read-back on 30 November showed EUR0 before billing had caught up. This is setup evidence only; it is not a measured final project bill. See [budget screenshot](screenshots/budget.png).

**Actual on D15:** not yet available. Record date, billing currency, scope and accumulated cost. Attach `docs/screenshots/day15-cost.png`, filtered by `projet=dscc`. If actual is in EUR, compare in that currency or record the exchange-rate source/date; do not relabel EUR as USD.

**Gap:** actual minus the equivalent-currency estimate. Explain service-level differences, free-tier sharing, usage and alert costs. Do not enter a fabricated zero.

**Cleanup after defence:** attach `deleted.png` showing `az group exists` is false, and `no-leftovers.png` showing the group list. Remove only project-owned leftovers. Record deletion date and verify no project resources remain active after 48 hours.
