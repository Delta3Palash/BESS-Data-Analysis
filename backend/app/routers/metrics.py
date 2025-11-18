"""Metrics and monitoring endpoints."""
from fastapi import APIRouter
from app.utils.metrics import get_metrics

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("")
async def metrics_endpoint():
    """
    Prometheus metrics endpoint.

    Exposes metrics for:
    - HTTP request counts and latencies
    - Database query performance
    - Cache hit/miss rates
    - Anomaly detection counts
    - Active request count
    """
    return get_metrics()
