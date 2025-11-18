"""Data management endpoints."""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.schemas import DataQueryRequest, DataQueryResponse
from app.services.database import get_db, BESSReading
from app.services.redis_service import RedisService, get_redis
from app.utils.metrics import record_cache_hit, record_cache_miss

router = APIRouter(prefix="/data", tags=["data"])


@router.post("/query", response_model=DataQueryResponse)
async def query_data(
    request: DataQueryRequest,
    db: AsyncSession = Depends(get_db),
    redis: RedisService = Depends(get_redis),
) -> DataQueryResponse:
    """
    Query BESS data with filtering and pagination.

    Supports:
    - Time range filtering (start_time, end_time)
    - Pagination (limit, offset)
    - Custom filters
    - Caching for improved performance
    """
    # Generate cache key
    cache_key = f"query:{request.start_time}:{request.end_time}:{request.limit}:{request.offset}"

    # Try to get from cache
    cached_result = await redis.get(cache_key)
    if cached_result:
        record_cache_hit()
        return DataQueryResponse(**cached_result)

    record_cache_miss()

    # Build query
    query = select(BESSReading)

    # Apply time filters
    if request.start_time:
        query = query.where(BESSReading.timestamp >= request.start_time)
    if request.end_time:
        query = query.where(BESSReading.timestamp <= request.end_time)

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    result = await db.execute(count_query)
    total_count = result.scalar() or 0

    # Apply pagination
    query = query.offset(request.offset).limit(request.limit)

    # Execute query
    result = await db.execute(query)
    readings = result.scalars().all()

    # Convert to dict
    data = [
        {
            "id": r.id,
            "timestamp": r.timestamp.isoformat(),
            "bmu_total_current": r.bmu_total_current,
            "soc": r.soc,
            "rack_voltage_deviation_mv": r.rack_voltage_deviation_mv,
            "temperature": r.temperature,
            "rack_current": r.rack_current,
        }
        for r in readings
    ]

    response = DataQueryResponse(
        total_count=total_count,
        returned_count=len(data),
        data=data,
    )

    # Cache the result
    await redis.set(cache_key, response.dict(), expire_seconds=300)

    return response


@router.get("/stats")
async def get_stats(
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Get statistical summary of BESS data."""
    # Get total records
    count_query = select(func.count()).select_from(BESSReading)
    result = await db.execute(count_query)
    total_records = result.scalar() or 0

    # Get date range
    min_date_query = select(func.min(BESSReading.timestamp))
    max_date_query = select(func.max(BESSReading.timestamp))

    min_result = await db.execute(min_date_query)
    max_result = await db.execute(max_date_query)

    min_date = min_result.scalar()
    max_date = max_result.scalar()

    # Get averages
    avg_soc_query = select(func.avg(BESSReading.soc))
    avg_current_query = select(func.avg(BESSReading.bmu_total_current))

    avg_soc_result = await db.execute(avg_soc_query)
    avg_current_result = await db.execute(avg_current_query)

    avg_soc = avg_soc_result.scalar()
    avg_current = avg_current_result.scalar()

    return {
        "total_records": total_records,
        "date_range": {
            "start": min_date.isoformat() if min_date else None,
            "end": max_date.isoformat() if max_date else None,
        },
        "averages": {
            "soc": round(avg_soc, 2) if avg_soc else 0,
            "bmu_total_current": round(avg_current, 2) if avg_current else 0,
        },
    }


@router.delete("/clear")
async def clear_data(
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Clear all BESS data (use with caution)."""
    from sqlalchemy import delete

    stmt = delete(BESSReading)
    await db.execute(stmt)
    await db.commit()

    return {"message": "All data cleared successfully"}
