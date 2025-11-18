"""Metrics middleware for Prometheus."""
import time
from prometheus_client import Counter, Histogram, Gauge
from fastapi import Request
from .logging import logger

# Define metrics
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)

REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "endpoint"],
    buckets=[0.01, 0.05, 0.1, 0.5, 1.0, 2.5, 5.0, 10.0],
)

REQUEST_IN_PROGRESS = Gauge(
    "http_requests_in_progress",
    "HTTP requests currently in progress",
    ["method", "endpoint"],
)

ACTIVE_CONNECTIONS = Gauge(
    "active_connections",
    "Number of active connections",
)


async def metrics_middleware(request: Request, call_next):
    """Middleware to collect request metrics."""
    # Skip metrics for metrics endpoint
    if request.url.path == "/metrics":
        return await call_next(request)

    method = request.method
    endpoint = request.url.path

    # Track in-progress requests
    REQUEST_IN_PROGRESS.labels(method=method, endpoint=endpoint).inc()

    # Track request timing
    start_time = time.time()

    try:
        response = await call_next(request)
        status = response.status_code
    except Exception as exc:
        status = 500
        logger.error(
            "request_error",
            method=method,
            endpoint=endpoint,
            error=str(exc),
        )
        raise
    finally:
        # Record metrics
        duration = time.time() - start_time

        REQUEST_COUNT.labels(
            method=method,
            endpoint=endpoint,
            status=status,
        ).inc()

        REQUEST_DURATION.labels(
            method=method,
            endpoint=endpoint,
        ).observe(duration)

        REQUEST_IN_PROGRESS.labels(
            method=method,
            endpoint=endpoint,
        ).dec()

        # Log request
        logger.info(
            "http_request",
            method=method,
            endpoint=endpoint,
            status=status,
            duration=f"{duration:.3f}s",
        )

    return response
