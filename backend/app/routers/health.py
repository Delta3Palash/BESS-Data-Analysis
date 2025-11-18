"""Health check endpoints."""
from fastapi import APIRouter, status
from pydantic import BaseModel
from datetime import datetime
import asyncio
from typing import Dict

from ..config import get_settings
from ..database import check_db_connection
from ..middleware.logging import logger

settings = get_settings()
router = APIRouter()


class HealthStatus(BaseModel):
    """Health status model."""

    status: str
    timestamp: datetime
    version: str
    environment: str


class DependencyHealth(BaseModel):
    """Dependency health status."""

    healthy: bool
    latency_ms: float | None = None
    error: str | None = None


class DetailedHealthStatus(BaseModel):
    """Detailed health status with dependencies."""

    status: str
    timestamp: datetime
    version: str
    environment: str
    dependencies: Dict[str, DependencyHealth]


async def check_postgres_health() -> DependencyHealth:
    """Check PostgreSQL connection."""
    try:
        import time
        start = time.time()
        is_healthy = await check_db_connection()
        latency = (time.time() - start) * 1000
        return DependencyHealth(
            healthy=is_healthy,
            latency_ms=round(latency, 2),
        )
    except Exception as e:
        logger.error("postgres_health_check_failed", error=str(e))
        return DependencyHealth(
            healthy=False,
            error=str(e),
        )


async def check_qdrant_health() -> DependencyHealth:
    """Check Qdrant connection."""
    try:
        from qdrant_client import QdrantClient
        import time

        start = time.time()
        client = QdrantClient(
            host=settings.QDRANT_HOST,
            port=settings.QDRANT_PORT,
            api_key=settings.QDRANT_API_KEY,
            timeout=5,
        )
        # Try to get collections
        collections = await asyncio.to_thread(client.get_collections)
        latency = (time.time() - start) * 1000

        return DependencyHealth(
            healthy=True,
            latency_ms=round(latency, 2),
        )
    except Exception as e:
        logger.error("qdrant_health_check_failed", error=str(e))
        return DependencyHealth(
            healthy=False,
            error=str(e),
        )


async def check_redis_health() -> DependencyHealth:
    """Check Redis connection."""
    try:
        import redis.asyncio as redis
        import time

        start = time.time()
        client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            password=settings.REDIS_PASSWORD,
            socket_connect_timeout=5,
        )
        await client.ping()
        latency = (time.time() - start) * 1000
        await client.close()

        return DependencyHealth(
            healthy=True,
            latency_ms=round(latency, 2),
        )
    except Exception as e:
        logger.error("redis_health_check_failed", error=str(e))
        return DependencyHealth(
            healthy=False,
            error=str(e),
        )


async def check_openai_health() -> DependencyHealth:
    """Check OpenAI API connectivity."""
    try:
        if not settings.OPENAI_API_KEY:
            return DependencyHealth(
                healthy=False,
                error="OPENAI_API_KEY not configured",
            )

        from openai import AsyncOpenAI
        import time

        start = time.time()
        client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY, timeout=5.0)

        # Simple API check
        models = await client.models.list()
        latency = (time.time() - start) * 1000

        return DependencyHealth(
            healthy=True,
            latency_ms=round(latency, 2),
        )
    except Exception as e:
        logger.error("openai_health_check_failed", error=str(e))
        return DependencyHealth(
            healthy=False,
            error=str(e),
        )


@router.get("/health", response_model=HealthStatus)
async def health_check():
    """
    Basic health check endpoint.

    Returns application status and basic information.
    """
    return HealthStatus(
        status="healthy",
        timestamp=datetime.utcnow(),
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT,
    )


@router.get("/health/detailed", response_model=DetailedHealthStatus)
async def detailed_health_check():
    """
    Detailed health check with dependency status.

    Checks all external dependencies:
    - PostgreSQL database
    - Qdrant vector database
    - Redis cache
    - OpenAI API
    """
    # Run all health checks in parallel
    postgres_health, qdrant_health, redis_health, openai_health = await asyncio.gather(
        check_postgres_health(),
        check_qdrant_health(),
        check_redis_health(),
        check_openai_health(),
        return_exceptions=True,
    )

    # Handle exceptions from gather
    def safe_health(result, name: str) -> DependencyHealth:
        if isinstance(result, Exception):
            logger.error(f"{name}_health_check_exception", error=str(result))
            return DependencyHealth(healthy=False, error=str(result))
        return result

    dependencies = {
        "postgres": safe_health(postgres_health, "postgres"),
        "qdrant": safe_health(qdrant_health, "qdrant"),
        "redis": safe_health(redis_health, "redis"),
        "openai": safe_health(openai_health, "openai"),
    }

    # Overall status is healthy only if all critical dependencies are healthy
    # (OpenAI is optional, so we don't fail on it)
    critical_deps = ["postgres", "qdrant", "redis"]
    all_critical_healthy = all(
        dependencies[dep].healthy for dep in critical_deps
    )

    overall_status = "healthy" if all_critical_healthy else "degraded"

    return DetailedHealthStatus(
        status=overall_status,
        timestamp=datetime.utcnow(),
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT,
        dependencies=dependencies,
    )


@router.get("/health/ready")
async def readiness_check():
    """
    Kubernetes readiness probe.

    Returns 200 if service is ready to accept traffic.
    """
    # Check critical dependencies
    postgres_ok = await check_db_connection()

    if postgres_ok:
        return {"status": "ready"}
    else:
        return {"status": "not ready"}, status.HTTP_503_SERVICE_UNAVAILABLE


@router.get("/health/live")
async def liveness_check():
    """
    Kubernetes liveness probe.

    Returns 200 if service is alive.
    """
    return {"status": "alive"}
