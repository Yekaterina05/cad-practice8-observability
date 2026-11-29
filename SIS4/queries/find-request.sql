fields @timestamp, correlationId, requestId, level,
       message, errorType, durationMs, statusCode
| filter correlationId = "sis4-error-001"
| sort @timestamp asc
