# Practice 8 — Observability, Operations and Cost

**Student:** Yekaterina Pyurko (23B151046), IT Management, KBTU  
**Region:** us-east-1  
**Validation date:** 29 November 2026

## Application

The Python 3.12 Lambda function `practice8-orders` writes orders to the DynamoDB table `practice8-orders` (String partition key `order_id`). Requests were invoked through Lambda console test events; API Gateway was not deployed in this practice.

## Custom metrics and structured logs

The application prints JSON Embedded Metric Format events to `/aws/lambda/practice8-orders`. Namespace: `Practice8/Orders`. Exactly two dimensions: `Stage=dev` and `Route=/orders`. Metrics: `OrdersCreated` (Count), `OrdersFailed` (Count), `RequestLatency` (Milliseconds). Correlation IDs and order IDs remain log fields, not metric dimensions. Logs have a seven-day retention policy.

## Saved Logs Insights query

Saved as `Practice8/practice8-errors-by-type`. Select only `/aws/lambda/practice8-orders`, last hour:

```sql
fields @timestamp, errorType, route, correlationId
| filter level = "ERROR"
| stats count(*) as errorCount by errorType, route
| sort errorCount desc
```

The observed result was RuntimeError, /orders, errorCount=3 at the time of the screenshot. Counts depend on the selected time range.

## Alarm and notification

`practice8-orders-failed`: OrdersFailed Sum >= 1, 60-second period, 1 of 1 datapoints; missing data is not breaching. This intentionally sensitive threshold demonstrates a lab failure. SNS topic: `practice8-alerts`; email subscription was confirmed. A controlled failure produced an OK → ALARM transition and an email notification. Investigate ERROR logs when it fires. Handled HTTP 500 responses do not increment the built-in Lambda Errors metric, so the application metric is used.

## Dashboard

[`dashboard.json`](dashboard.json) is the exported dashboard definition, with traffic (Invocations Sum), errors (OrdersFailed Sum), latency (Duration p50/p95/p99), saturation (ConcurrentExecutions Maximum), and alarm status. Every metric widget uses a 60-second period. Percentiles overlap when a period contains very few requests.

## Tracing

Lambda active tracing was enabled. ADOT layer: `arn:aws:lambda:us-east-1:615299751070:layer:AWSOpenTelemetryDistroPython:33`. Environment variables:

```text
AWS_LAMBDA_EXEC_WRAPPER=/opt/otel-instrument
OTEL_AWS_APPLICATION_SIGNALS_ENABLED=false
```

An individual successful trace showed Client → Lambda Context → Lambda Function → application → DynamoDB. Observed trace ID: `1-6b0c0848-66869e0b5895c58c6b21cf8a`. The displayed timeline showed a 60 ms Lambda service segment and a 27 ms successful DynamoDB call. These are measurements from one request, not a benchmark.

## Budget

The existing `CAD-Monthly-Budget` ($1) was reused. Saved alerts: actual cost >50% ($0.50), actual cost >100% ($1), and forecast cost >100%. A budget sends notifications; it does not cap spending. No claim of zero billing is made.

## Validation

- `{"amount":100}` → HTTP-style statusCode 201 and created order ID.
- `{"simulate_error":true}` → handled statusCode 500 and RuntimeError log.
- Three custom metrics were visible in CloudWatch.
- Alarm reached ALARM and SNS email arrived.
- Saved query returned grouped errors.
- Dashboard displayed all five widgets.
- Successful requests after ADOT setup produced DynamoDB traces.

See [evidence/](evidence/) for console screenshots supplied during the exercise.

## Retention and cleanup

Log retention is seven days. No custom 100% sampling rule was created. One dashboard was created, with no spare dashboards. Resources were retained for SIS 4; full teardown was not performed. After the course demo, remove the practice Lambda, DynamoDB table, alarm, SNS topic/subscription, dashboard, saved query, log group and dedicated IAM role/policies if no longer needed. Keep the account budget. Do not delete resources still required for SIS 4.

## Submission status

AWS setup and screenshots are documented here. This package must be committed to the course repository; local packaging alone does not establish a remote commit. The screenshots do not independently show the budget recurrence setting or the saved dashboard confirmation; verify those settings in the console before final submission.
