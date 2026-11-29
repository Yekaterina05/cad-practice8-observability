import json
import time
import uuid
from datetime import datetime, timezone
from decimal import Decimal

import boto3

table = boto3.resource("dynamodb").Table("practice8-orders")


def lambda_handler(event, context):
    started = time.perf_counter()
    headers = {k.lower(): v for k, v in (event.get("headers") or {}).items()}
    cid = headers.get("x-correlation-id") or str(uuid.uuid4())
    order_id = str(uuid.uuid4())
    status = 201
    error_type = None
    try:
        body = event.get("body")
        if isinstance(body, str):
            data = json.loads(body)
        elif isinstance(body, dict):
            data = body
        else:
            data = event
        if data.get("simulate_error") is True:
            raise RuntimeError("Controlled demo failure")
        table.put_item(Item={
            "order_id": order_id,
            "status": "created",
            "amount": Decimal(str(data.get("amount", 100))),
            "correlationId": cid,
            "created_at": datetime.now(timezone.utc).isoformat()
        })
        result = {"order_id": order_id, "status": "created"}
    except Exception as exc:
        status = 500
        error_type = type(exc).__name__
        result = {"message": "Order creation failed"}
    duration_ms = round((time.perf_counter() - started) * 1000, 2)
    failed = int(status >= 500)
    record = {
        "_aws": {
            "Timestamp": int(time.time() * 1000),
            "CloudWatchMetrics": [{
                "Namespace": "Practice8/Orders",
                "Dimensions": [["Stage", "Route"]],
                "Metrics": [
                    {"Name": "OrdersCreated", "Unit": "Count"},
                    {"Name": "OrdersFailed", "Unit": "Count"},
                    {"Name": "RequestLatency", "Unit": "Milliseconds"}
                ]
            }]
        },
        "Stage": "dev", "Route": "/orders",
        "OrdersCreated": 1 - failed, "OrdersFailed": failed,
        "RequestLatency": duration_ms, "durationMs": duration_ms,
        "route": "/orders", "level": "ERROR" if failed else "INFO",
        "message": "order_failed" if failed else "order_created",
        "correlationId": cid, "requestId": context.aws_request_id,
        "orderId": order_id, "statusCode": status
    }
    if error_type:
        record["errorType"] = error_type
    print(json.dumps(record))
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json", "X-Correlation-Id": cid},
        "body": json.dumps(result)
    }
