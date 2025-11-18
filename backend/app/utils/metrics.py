"""Prometheus metrics for API monitoring."""
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from fastapi import Response


# Define metrics
http_requests_total = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status_code"],
)

http_request_duration_seconds = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "endpoint"],
    buckets=[0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0],
)

active_requests = Gauge(
    "active_requests",
    "Number of active requests",
)

database_queries_total = Counter(
    "database_queries_total",
    "Total database queries",
    ["operation"],
)

database_query_duration_seconds = Histogram(
    "database_query_duration_seconds",
    "Database query duration in seconds",
    ["operation"],
)

cache_hits_total = Counter(
    "cache_hits_total",
    "Total cache hits",
)

cache_misses_total = Counter(
    "cache_misses_total",
    "Total cache misses",
)

anomalies_detected_total = Counter(
    "anomalies_detected_total",
    "Total anomalies detected",
    ["severity"],
)


def record_request(method: str, endpoint: str, status_code: int, duration: float) -> None:
    """Record metrics for an HTTP request."""
    http_requests_total.labels(method=method, endpoint=endpoint, status_code=status_code).inc()
    http_request_duration_seconds.labels(method=method, endpoint=endpoint).observe(duration)


def record_db_query(operation: str, duration: float) -> None:
    """Record metrics for a database query."""
    database_queries_total.labels(operation=operation).inc()
    database_query_duration_seconds.labels(operation=operation).observe(duration)


def record_cache_hit() -> None:
    """Record a cache hit."""
    cache_hits_total.inc()


def record_cache_miss() -> None:
    """Record a cache miss."""
    cache_misses_total.inc()


def record_anomaly(severity: str) -> None:
    """Record an anomaly detection."""
    anomalies_detected_total.labels(severity=severity).inc()


def get_metrics() -> Response:
    """Get Prometheus metrics in the expected format."""
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )
