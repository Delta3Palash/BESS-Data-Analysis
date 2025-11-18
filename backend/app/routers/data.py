"""Data management endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel

from ..database import get_db
from ..models.bess import BESSData, WarningData
from ..middleware.logging import logger

router = APIRouter()


# Pydantic schemas for request/response
class BESSDataResponse(BaseModel):
    """BESS data response schema."""

    id: int
    timestamp: datetime
    bmu1_total_current: float | None
    soc: float | None
    sbmu5_current: float | None
    sbmu7_current: float | None
    sbmu11_current: float | None
    sbmu12_current: float | None

    class Config:
        from_attributes = True


class WarningDataResponse(BaseModel):
    """Warning data response schema."""

    id: int
    timestamp: datetime
    soc: float | None
    voltage_deviation: float | None
    warning_triggered: int
    rack_current: float | None
    rack_avg_temp: float | None

    class Config:
        from_attributes = True


class DataStats(BaseModel):
    """Data statistics."""

    total_records: int
    date_range: dict
    soc_range: dict | None = None


@router.get("/data/bess", response_model=List[BESSDataResponse])
async def get_bess_data(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    min_soc: Optional[float] = None,
    max_soc: Optional[float] = None,
    db: Session = Depends(get_db),
):
    """
    Get BESS operational data (Task 1).

    Supports filtering by:
    - Date range (start_date, end_date)
    - SOC range (min_soc, max_soc)
    - Pagination (skip, limit)
    """
    query = db.query(BESSData)

    # Apply filters
    if start_date:
        query = query.filter(BESSData.timestamp >= start_date)
    if end_date:
        query = query.filter(BESSData.timestamp <= end_date)
    if min_soc is not None:
        query = query.filter(BESSData.soc >= min_soc)
    if max_soc is not None:
        query = query.filter(BESSData.soc <= max_soc)

    # Apply pagination and ordering
    data = query.order_by(BESSData.timestamp.desc()).offset(skip).limit(limit).all()

    logger.info(
        "bess_data_retrieved",
        count=len(data),
        filters={
            "start_date": start_date,
            "end_date": end_date,
            "min_soc": min_soc,
            "max_soc": max_soc,
        },
    )

    return data


@router.get("/data/warnings", response_model=List[WarningDataResponse])
async def get_warning_data(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    warnings_only: bool = Query(False),
    db: Session = Depends(get_db),
):
    """
    Get warning data (Task 2).

    Supports filtering by:
    - Date range (start_date, end_date)
    - Warnings only (warnings_only=true)
    - Pagination (skip, limit)
    """
    query = db.query(WarningData)

    # Apply filters
    if start_date:
        query = query.filter(WarningData.timestamp >= start_date)
    if end_date:
        query = query.filter(WarningData.timestamp <= end_date)
    if warnings_only:
        query = query.filter(WarningData.warning_triggered == 1)

    # Apply pagination and ordering
    data = query.order_by(WarningData.timestamp.desc()).offset(skip).limit(limit).all()

    logger.info(
        "warning_data_retrieved",
        count=len(data),
        warnings_only=warnings_only,
    )

    return data


@router.get("/data/bess/stats", response_model=DataStats)
async def get_bess_stats(db: Session = Depends(get_db)):
    """
    Get BESS data statistics.

    Returns:
    - Total record count
    - Date range
    - SOC range
    """
    from sqlalchemy import func

    total = db.query(func.count(BESSData.id)).scalar()

    if total == 0:
        return DataStats(
            total_records=0,
            date_range={"min": None, "max": None},
            soc_range={"min": None, "max": None},
        )

    date_range = db.query(
        func.min(BESSData.timestamp),
        func.max(BESSData.timestamp),
    ).first()

    soc_range = db.query(
        func.min(BESSData.soc),
        func.max(BESSData.soc),
    ).first()

    return DataStats(
        total_records=total,
        date_range={
            "min": date_range[0],
            "max": date_range[1],
        },
        soc_range={
            "min": soc_range[0],
            "max": soc_range[1],
        },
    )


@router.get("/data/warnings/stats", response_model=DataStats)
async def get_warning_stats(db: Session = Depends(get_db)):
    """
    Get warning data statistics.

    Returns:
    - Total record count
    - Warning count
    - Date range
    """
    from sqlalchemy import func

    total = db.query(func.count(WarningData.id)).scalar()
    warning_count = db.query(func.count(WarningData.id)).filter(
        WarningData.warning_triggered == 1
    ).scalar()

    if total == 0:
        return DataStats(
            total_records=0,
            date_range={"min": None, "max": None},
        )

    date_range = db.query(
        func.min(WarningData.timestamp),
        func.max(WarningData.timestamp),
    ).first()

    return DataStats(
        total_records=total,
        date_range={
            "min": date_range[0],
            "max": date_range[1],
        },
        soc_range={
            "total_warnings": warning_count,
            "warning_rate": round(warning_count / total * 100, 2) if total > 0 else 0,
        },
    )


@router.post("/data/upload/bess")
async def upload_bess_data(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """
    Upload BESS data from CSV file.

    Expected CSV columns:
    - timestamp, BMU1_total_current, SOC, SBMU1-12 currents, etc.
    """
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="File must be a CSV")

    try:
        import pandas as pd
        import io

        # Read CSV
        contents = await file.read()
        df = pd.read_csv(io.StringIO(contents.decode('utf-8')))

        logger.info("csv_uploaded", filename=file.filename, rows=len(df))

        # Process and insert data
        # This is a placeholder - actual implementation would parse CSV columns
        # and map to BESSData model

        return {
            "status": "success",
            "filename": file.filename,
            "rows_processed": len(df),
        }

    except Exception as e:
        logger.error("csv_upload_failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
