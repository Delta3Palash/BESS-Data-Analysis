"""
API endpoints for cell/rack measurements.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Optional
from datetime import datetime
import math

from database import get_db
from models import RackMeasurement
from schemas import (
    RackMeasurementResponse,
    RackMeasurementCreate,
    RackMeasurementUpdate,
    PaginatedResponse,
    TimeRangeQuery,
    AggregateStats,
)

router = APIRouter(prefix="/cells", tags=["cells"])


@router.get("/", response_model=PaginatedResponse)
def list_cells(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=1000, description="Items per page"),
    soc_min: Optional[float] = Query(None, description="Minimum SOC filter"),
    soc_max: Optional[float] = Query(None, description="Maximum SOC filter"),
    start_time: Optional[datetime] = Query(None, description="Start timestamp filter"),
    end_time: Optional[datetime] = Query(None, description="End timestamp filter"),
    warnings_only: bool = Query(False, description="Show only warning conditions"),
    db: Session = Depends(get_db)
):
    """
    List rack measurements with pagination and filtering.

    - **page**: Page number (starts at 1)
    - **page_size**: Number of items per page
    - **soc_min/soc_max**: Filter by State of Charge range
    - **start_time/end_time**: Filter by timestamp range
    - **warnings_only**: Show only measurements with warning conditions (SOC >= 10% AND voltage_deviation >= 50mV)
    """
    # Build query
    query = db.query(RackMeasurement)

    # Apply filters
    if soc_min is not None:
        query = query.filter(RackMeasurement.soc >= soc_min)
    if soc_max is not None:
        query = query.filter(RackMeasurement.soc <= soc_max)
    if start_time:
        query = query.filter(RackMeasurement.timestamp >= start_time)
    if end_time:
        query = query.filter(RackMeasurement.timestamp <= end_time)
    if warnings_only:
        query = query.filter(
            and_(
                RackMeasurement.soc >= 10.0,
                RackMeasurement.rack_voltage_deviation_mv >= 50.0
            )
        )

    # Get total count
    total = query.count()

    # Apply pagination
    offset = (page - 1) * page_size
    items = query.order_by(RackMeasurement.timestamp.desc()).offset(offset).limit(page_size).all()

    # Calculate total pages
    total_pages = math.ceil(total / page_size) if total > 0 else 1

    # Convert to response models
    response_items = [RackMeasurementResponse.from_orm(item) for item in items]

    return PaginatedResponse(
        items=response_items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get("/{cell_id}", response_model=RackMeasurementResponse)
def get_cell(cell_id: int, db: Session = Depends(get_db)):
    """
    Get a specific rack measurement by ID.
    """
    cell = db.query(RackMeasurement).filter(RackMeasurement.id == cell_id).first()

    if not cell:
        raise HTTPException(status_code=404, detail=f"Cell measurement {cell_id} not found")

    return RackMeasurementResponse.from_orm(cell)


@router.post("/", response_model=RackMeasurementResponse, status_code=201)
def create_cell(cell_data: RackMeasurementCreate, db: Session = Depends(get_db)):
    """
    Create a new rack measurement.
    """
    cell = RackMeasurement(**cell_data.model_dump())
    db.add(cell)
    db.commit()
    db.refresh(cell)

    return RackMeasurementResponse.from_orm(cell)


@router.put("/{cell_id}", response_model=RackMeasurementResponse)
def update_cell(
    cell_id: int,
    cell_data: RackMeasurementUpdate,
    db: Session = Depends(get_db)
):
    """
    Update an existing rack measurement.
    """
    cell = db.query(RackMeasurement).filter(RackMeasurement.id == cell_id).first()

    if not cell:
        raise HTTPException(status_code=404, detail=f"Cell measurement {cell_id} not found")

    # Update fields
    update_data = cell_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(cell, field, value)

    db.commit()
    db.refresh(cell)

    return RackMeasurementResponse.from_orm(cell)


@router.delete("/{cell_id}", status_code=204)
def delete_cell(cell_id: int, db: Session = Depends(get_db)):
    """
    Delete a rack measurement.
    """
    cell = db.query(RackMeasurement).filter(RackMeasurement.id == cell_id).first()

    if not cell:
        raise HTTPException(status_code=404, detail=f"Cell measurement {cell_id} not found")

    db.delete(cell)
    db.commit()

    return None


@router.get("/stats/aggregate", response_model=AggregateStats)
def get_aggregate_stats(
    soc_min: Optional[float] = Query(None),
    soc_max: Optional[float] = Query(None),
    start_time: Optional[datetime] = Query(None),
    end_time: Optional[datetime] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Get aggregate statistics for rack measurements.

    Returns count, average/min/max SOC, voltage deviation stats, etc.
    """
    # Build query
    query = db.query(RackMeasurement)

    # Apply filters
    if soc_min is not None:
        query = query.filter(RackMeasurement.soc >= soc_min)
    if soc_max is not None:
        query = query.filter(RackMeasurement.soc <= soc_max)
    if start_time:
        query = query.filter(RackMeasurement.timestamp >= start_time)
    if end_time:
        query = query.filter(RackMeasurement.timestamp <= end_time)

    # Calculate aggregates
    stats = query.with_entities(
        func.count(RackMeasurement.id).label('count'),
        func.avg(RackMeasurement.soc).label('avg_soc'),
        func.min(RackMeasurement.soc).label('min_soc'),
        func.max(RackMeasurement.soc).label('max_soc'),
        func.avg(RackMeasurement.rack_voltage_deviation_mv).label('avg_voltage_deviation'),
        func.max(RackMeasurement.rack_voltage_deviation_mv).label('max_voltage_deviation'),
        func.avg((RackMeasurement.rack_max_temp + RackMeasurement.rack_min_temp) / 2).label('avg_temperature'),
    ).first()

    # Count warnings
    warning_query = query.filter(
        and_(
            RackMeasurement.soc >= 10.0,
            RackMeasurement.rack_voltage_deviation_mv >= 50.0
        )
    )
    warning_count = warning_query.count()

    return AggregateStats(
        count=stats.count or 0,
        avg_soc=float(stats.avg_soc) if stats.avg_soc is not None else None,
        min_soc=float(stats.min_soc) if stats.min_soc is not None else None,
        max_soc=float(stats.max_soc) if stats.max_soc is not None else None,
        avg_voltage_deviation=float(stats.avg_voltage_deviation) if stats.avg_voltage_deviation is not None else None,
        max_voltage_deviation=float(stats.max_voltage_deviation) if stats.max_voltage_deviation is not None else None,
        avg_temperature=float(stats.avg_temperature) if stats.avg_temperature is not None else None,
        warning_count=warning_count
    )


@router.get("/stats/warnings", response_model=List[RackMeasurementResponse])
def get_warnings(
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of warnings to return"),
    db: Session = Depends(get_db)
):
    """
    Get measurements with warning conditions.

    Warning condition: SOC >= 10% AND voltage_deviation >= 50mV
    """
    warnings = db.query(RackMeasurement).filter(
        and_(
            RackMeasurement.soc >= 10.0,
            RackMeasurement.rack_voltage_deviation_mv >= 50.0
        )
    ).order_by(RackMeasurement.timestamp.desc()).limit(limit).all()

    return [RackMeasurementResponse.from_orm(w) for w in warnings]


@router.get("/stats/time-series")
def get_time_series(
    start_time: datetime = Query(..., description="Start timestamp"),
    end_time: datetime = Query(..., description="End timestamp"),
    interval: str = Query("1h", description="Aggregation interval (e.g., 1h, 30m, 1d)"),
    db: Session = Depends(get_db)
):
    """
    Get time-series data for visualization.

    Aggregates measurements by time interval.
    """
    # This is a simplified version - for production, use PostgreSQL's date_trunc
    measurements = db.query(RackMeasurement).filter(
        and_(
            RackMeasurement.timestamp >= start_time,
            RackMeasurement.timestamp <= end_time
        )
    ).order_by(RackMeasurement.timestamp).all()

    return [RackMeasurementResponse.from_orm(m) for m in measurements]
