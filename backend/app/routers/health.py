"""Health check endpoints."""
from datetime import datetime
from fastapi import APIRouter, Depends
from app.models.schemas import HealthCheckResponse, HealthStatus
from app.services.database import check_db_health
from app.services.redis_service import RedisService, get_redis
from app.services.qdrant_service import QdrantService, get_qdrant
from app.services.openai_service import OpenAIService, get_openai
from app.config import get_settings

router = APIRouter(prefix="/health", tags=["health"])
settings = get_settings()


@router.get("", response_model=HealthCheckResponse)
async def health_check(
    redis: RedisService = Depends(get_redis),
    qdrant: QdrantService = Depends(get_qdrant),
    openai: OpenAIService = Depends(get_openai),
) -> HealthCheckResponse:
    """
    Comprehensive health check for all external dependencies.

    Validates:
    - PostgreSQL database connection
    - Redis cache connection
    - Qdrant vector database connection
    - OpenAI API connectivity

    Returns health status, latency, and service details.
    """
    services = []

    # Check PostgreSQL
    db_healthy, db_latency, db_details = await check_db_health()
    services.append(
        HealthStatus(
            service="postgresql",
            status="healthy" if db_healthy else "unhealthy",
            latency_ms=db_latency,
            details=db_details,
        )
    )

    # Check Redis
    redis_healthy, redis_latency, redis_details = await redis.check_health()
    services.append(
        HealthStatus(
            service="redis",
            status="healthy" if redis_healthy else "unhealthy",
            latency_ms=redis_latency,
            details=redis_details,
        )
    )

    # Check Qdrant
    qdrant_healthy, qdrant_latency, qdrant_details = await qdrant.check_health()
    services.append(
        HealthStatus(
            service="qdrant",
            status="healthy" if qdrant_healthy else "unhealthy",
            latency_ms=qdrant_latency,
            details=qdrant_details,
        )
    )

    # Check OpenAI
    openai_healthy, openai_latency, openai_details = await openai.check_health()
    services.append(
        HealthStatus(
            service="openai",
            status="healthy" if openai_healthy else "unhealthy",
            latency_ms=openai_latency,
            details=openai_details,
        )
    )

    # Determine overall status
    all_healthy = all(s.status == "healthy" for s in services)
    any_unhealthy = any(s.status == "unhealthy" for s in services)

    if all_healthy:
        overall_status = "healthy"
    elif any_unhealthy:
        overall_status = "unhealthy"
    else:
        overall_status = "degraded"

    return HealthCheckResponse(
        status=overall_status,
        timestamp=datetime.now(),
        services=services,
        version=settings.APP_VERSION,
    )


@router.get("/liveness")
async def liveness() -> dict:
    """Simple liveness probe for Kubernetes."""
    return {"status": "alive"}


@router.get("/readiness")
async def readiness() -> dict:
    """
    Readiness probe - checks if service can handle requests.
    """
    # Quick database check
    db_healthy, _, _ = await check_db_health()

    if db_healthy:
        return {"status": "ready"}
    else:
        return {"status": "not_ready"}
