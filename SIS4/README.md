# SIS 4 — Observability and Cost Management

**Yekaterina Pyurko · IT Management · 29 November 2026 · us-east-1**

Extension of Practice 8. Existing Practice 8 dashboard JSON and evidence remain in the repository's Practice8_Pyurko_Submission folder.

## Implementation

Python 3.12 Lambda `practice8-orders` writes orders to the DynamoDB on-demand table of the same name. Structured JSON/EMF logs publish OrdersCreated, OrdersFailed and RequestLatency under Practice8/Orders with Stage=dev and Route=/orders. IDs are log fields, not metric dimensions.

Each application log includes correlationId, requestId, orderId, level, message, durationMs and statusCode. Failures include errorType. The incoming X-Correlation-Id is reused or a UUID is generated; the ID is returned in the response header and stored with a successful order. Full incoming payloads and credentials are not logged.

Practice 8 provided an OrdersFailed alarm with confirmed SNS email delivery, a five-widget dashboard (traffic, errors, latency, saturation and alarm status) and active tracing with ADOT including a DynamoDB call. ADOT layer and execution wrapper are deployment settings, not implemented in the source file alone.

## Verification

| Test | Observed result |
|---|---|
| Success, sis4-success-001 | 201, created order and returned correlation header |
| Controlled failure, sis4-error-001 | 500, ERROR, RuntimeError, OrdersFailed=1 |
| Logs Insights correlation search | One matching failure record |
| Query saved | SIS4-Find-request-by-correlationId |
| Warm success | 88.68 ms duration; 89 ms billed; 128 MB allocated |
| Cold success | 302.73 ms duration; 1277.02 ms initialization; 1580 ms billed |

These are individual observations, not production averages. Test events are in tests/. Queries are in queries/. The source preserves the demonstrated lab implementation; malformed input validation is not separately demonstrated.

## Cost estimate

[Shared AWS Pricing Calculator estimate](https://calculator.aws/#/estimate?id=f1a076a403adfc29cc96b8815744d93b7108c687)

[Original calculator CSV](SIS4_Pyurko_Orders_dev.csv)

| Service | Monthly USD, displayed |
|---|---:|
| Lambda | 0.04 |
| DynamoDB | 0.09 |
| CloudWatch | 1.05 |
| X-Ray | 0.50 |
| SNS | 0.00 (rounded) |
| **Total** | **1.68** |

Displayed annual total: USD 20.16. Upfront: USD 0. This is a planning estimate, not a measured AWS bill.

### Assumptions and limitations

- 100,000 successful requests/month, x86 Lambda, 128 MB, 89 ms warm baseline, 512 MB ephemeral storage. Lambda Free Tier excluded.
- One standard DynamoDB write per request, item up to 1 KB, zero application reads and 0.1 GB stored. Storage represents a one-month scenario and grows without deletion.
- Three custom metrics assumed active throughout the month, one standard alarm and one dashboard. 0.1 GB log ingestion and 0.1 GB Logs Insights scanning/month are assumptions, not measured averages.
- Calculator log archival assumes one month; actual lab retention was seven days. Dashboard calculation includes its own free-tier allowance. Other sections use their calculator-specific allowance treatment: this is not a uniformly pre-free-tier total.
- X-Ray assumes 100% sampling as an upper bound, 30 queries/month and 100 traces/query. No 100% sampling rule was created in AWS.
- SNS assumes 100 publishes and 100 email deliveries/month, one email subscriber. Notifications occur on alarm transitions, not on every failed invocation.
- API Gateway was not deployed and is excluded. Taxes, credits, additional API usage and changes in traffic are excluded.
- CSV contains default mobile OTEL configuration fields; no mobile workload is claimed or deployed.

Allocated average: **USD 1.68 / 100,000 = USD 0.0000168/request**. This distributes fixed monitoring/storage charges across traffic; it is not the marginal cost of one additional request.

Cold-start sensitivity: using the observed 1580 ms cold and 89 ms warm billed durations, a hypothetical 1% cold-start share gives 103.91 ms average billed duration. The actual monthly cold-start share was not measured; the calculator uses the warm baseline only.

## Tags and billing

Tags configured for the lab: Project=SIS4-Orders, Environment=dev, Owner=Yekaterina-Pyurko. Environment activation as a billing allocation tag was verified. Project/Owner activation was not confirmed. Environment was not yet selectable in Cost Explorer during verification; actual spend grouped by dev is not demonstrated.

The existing account-wide USD 1 budget with actual-cost alerts at 50% and 100% was retained. Account billing totals are not treated as task-specific costs. The hypothetical monthly estimate exceeds this budget; the budget is an alert, not a spending cap.

## Cleanup

Cleanup verified **29 November 2026, 18:43 Asia/Almaty**:

- Lambda practice8-orders and DynamoDB practice8-orders removed.
- Lab alarm, dashboard and /aws/lambda/practice8-orders log group removed.
- SNS topic and subscription removed.
- Both saved Logs Insights queries removed.
- Dedicated execution role and its inline/customer-managed policies removed.

Screenshots and read-only CLI checks were used for verification. Budget, billing tag activation, GitHub repository and calculator estimate were retained. Historical metrics/traces expire under AWS retention; they were not manually deleted. This is lab cleanup, not an account-wide zero-cost audit.

## Evidence and submission

Test responses, JSON error record, successful correlation query, saved-query confirmation, warm/cold execution summaries, cost calculator, Environment activation and cleanup were captured during the lab. Screenshots remain in the submission materials and are not bundled here for public upload. No new final PDF report is included in this archive.

## AI disclosure

Generative AI assisted with code, configuration guidance, troubleshooting and documentation.
