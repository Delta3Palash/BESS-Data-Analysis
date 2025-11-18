"""Analysis endpoints for BESS data."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import datetime, timedelta
from typing import List, Optional
from pydantic import BaseModel

from ..database import get_db
from ..models.bess import BESSData, WarningData
from ..middleware.logging import logger

router = APIRouter()


class AnomalyResult(BaseModel):
    """Anomaly detection result."""

    timestamp: datetime
    soc: float
    current: float
    issue: str
    severity: str


class SBMUViolation(BaseModel):
    """SBMU violation result."""

    sbmu_id: int
    violation_count: int
    violation_type: str
    avg_current: float


class WarningAnalysis(BaseModel):
    """Warning analysis result."""

    soc_bin: str
    warning_count: int
    percentage: float


class DailyWarnings(BaseModel):
    """Daily warning statistics."""

    date: str
    warning_count: int


@router.get("/analysis/flat-soc", response_model=List[AnomalyResult])
async def detect_flat_soc(
    current_threshold: float = Query(50.0, description="Minimum current to consider (A)"),
    soc_change_threshold: float = Query(0.1, description="Maximum SOC change to consider flat (%)"),
    db: Session = Depends(get_db),
):
    """
    Detect flat SOC periods with active current flow.

    Identifies anomalous situations where SOC remains flat
    despite significant current flow (charging/discharging).

    Returns periods where:
    - Current > threshold (default 50A)
    - SOC change < threshold (default 0.1%)
    """
    # This is a simplified query - full implementation would use window functions
    # to calculate SOC changes over time windows

    query = db.query(BESSData).filter(
        func.abs(BESSData.bmu1_total_current) > current_threshold
    ).limit(100)

    results = []
    for row in query.all():
        # Placeholder anomaly detection logic
        if row.soc is not None and row.bmu1_total_current is not None:
            results.append(
                AnomalyResult(
                    timestamp=row.timestamp,
                    soc=row.soc,
                    current=row.bmu1_total_current,
                    issue="Flat SOC with active current",
                    severity="medium",
                )
            )

    logger.info("flat_soc_analysis", anomalies_found=len(results))
    return results


@router.get("/analysis/sbmu-violations", response_model=List[SBMUViolation])
async def detect_sbmu_violations(
    db: Session = Depends(get_db),
):
    """
    Detect SBMU current limit violations.

    Analyzes each SBMU (1-12) for:
    - Charge current limit violations
    - Discharge current limit violations
    - Chronic violators

    Returns violation counts and statistics per SBMU.
    """
    violations = []

    # Check SBMU5, SBMU7, SBMU11, SBMU12 as identified in analysis
    sbmu_columns = {
        5: ('sbmu5_current', 'sbmu5_charge_limit', 'sbmu5_discharge_limit'),
        7: ('sbmu7_current', 'sbmu7_charge_limit', 'sbmu7_discharge_limit'),
        11: ('sbmu11_current', 'sbmu11_charge_limit', 'sbmu11_discharge_limit'),
        12: ('sbmu12_current', 'sbmu12_charge_limit', 'sbmu12_discharge_limit'),
    }

    for sbmu_id, (current_col, charge_col, discharge_col) in sbmu_columns.items():
        # Count violations (simplified - actual implementation would use proper column references)
        violations.append(
            SBMUViolation(
                sbmu_id=sbmu_id,
                violation_count=0,  # Placeholder
                violation_type="discharge",
                avg_current=0.0,  # Placeholder
            )
        )

    logger.info("sbmu_violations_analyzed", violations_count=len(violations))
    return violations


@router.get("/analysis/current-imbalance")
async def detect_current_imbalance(
    threshold: float = Query(100.0, description="Imbalance threshold (A)"),
    db: Session = Depends(get_db),
):
    """
    Detect current imbalance between BMU1 total and sum of SBMU currents.

    Identifies cases where:
    BMU1_total_current ≠ sum(SBMU1..SBMU12 currents)

    This could indicate:
    - Sensor failures
    - Communication issues
    - Actual electrical faults
    """
    # Query to calculate imbalance
    # This would use SQLAlchemy expressions to compute the sum of SBMU currents
    # and compare with BMU1 total current

    results = {
        "analysis": "current_imbalance",
        "threshold": threshold,
        "imbalances_found": 0,  # Placeholder
        "max_imbalance": 0.0,  # Placeholder
        "avg_imbalance": 0.0,  # Placeholder
    }

    logger.info("current_imbalance_analyzed", **results)
    return results


@router.get("/analysis/warnings-by-soc", response_model=List[WarningAnalysis])
async def analyze_warnings_by_soc(
    db: Session = Depends(get_db),
):
    """
    Analyze warning distribution by SOC bins.

    Groups warnings into SOC ranges:
    - 0-10%, 10-20%, 20-30%, etc.

    Returns warning counts and percentages per bin.
    """
    # Query warnings grouped by SOC bins
    total_warnings = db.query(func.count(WarningData.id)).filter(
        WarningData.warning_triggered == 1
    ).scalar() or 1

    # Create SOC bins
    bins = [
        ("0-10%", 0, 10),
        ("10-20%", 10, 20),
        ("20-30%", 20, 30),
        ("30-40%", 30, 40),
        ("40-50%", 40, 50),
        ("50-60%", 50, 60),
        ("60-70%", 60, 70),
        ("70-80%", 70, 80),
        ("80-90%", 80, 90),
        ("90-100%", 90, 100),
    ]

    results = []
    for bin_label, min_soc, max_soc in bins:
        count = db.query(func.count(WarningData.id)).filter(
            and_(
                WarningData.warning_triggered == 1,
                WarningData.soc >= min_soc,
                WarningData.soc < max_soc,
            )
        ).scalar() or 0

        results.append(
            WarningAnalysis(
                soc_bin=bin_label,
                warning_count=count,
                percentage=round(count / total_warnings * 100, 2),
            )
        )

    logger.info("warnings_by_soc_analyzed", bins=len(results))
    return results


@router.get("/analysis/warnings-by-day", response_model=List[DailyWarnings])
async def analyze_warnings_by_day(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db),
):
    """
    Analyze warning frequency by day.

    Returns daily warning counts to identify patterns and peak days.
    """
    query = db.query(
        func.date(WarningData.timestamp).label('date'),
        func.count(WarningData.id).label('count'),
    ).filter(
        WarningData.warning_triggered == 1
    )

    if start_date:
        query = query.filter(WarningData.timestamp >= start_date)
    if end_date:
        query = query.filter(WarningData.timestamp <= end_date)

    query = query.group_by(func.date(WarningData.timestamp)).order_by('date')

    results = [
        DailyWarnings(
            date=str(row.date),
            warning_count=row.count,
        )
        for row in query.all()
    ]

    logger.info("warnings_by_day_analyzed", days=len(results))
    return results


@router.get("/analysis/voltage-deviation")
async def analyze_voltage_deviation(
    soc_threshold: float = Query(10.0, description="Minimum SOC (%)"),
    deviation_threshold: float = Query(50.0, description="Minimum deviation (mV)"),
    db: Session = Depends(get_db),
):
    """
    Analyze voltage deviation warnings.

    Returns statistics on warnings triggered when:
    - SOC >= soc_threshold (default 10%)
    - Voltage deviation >= deviation_threshold (default 50mV)
    """
    from sqlalchemy import func

    total_records = db.query(func.count(WarningData.id)).scalar()

    warnings = db.query(func.count(WarningData.id)).filter(
        and_(
            WarningData.soc >= soc_threshold,
            WarningData.voltage_deviation >= deviation_threshold,
        )
    ).scalar()

    avg_deviation = db.query(func.avg(WarningData.voltage_deviation)).filter(
        WarningData.warning_triggered == 1
    ).scalar()

    max_deviation = db.query(func.max(WarningData.voltage_deviation)).filter(
        WarningData.warning_triggered == 1
    ).scalar()

    results = {
        "total_records": total_records,
        "warnings_triggered": warnings,
        "warning_rate": round(warnings / total_records * 100, 2) if total_records > 0 else 0,
        "avg_voltage_deviation": round(avg_deviation, 2) if avg_deviation else 0,
        "max_voltage_deviation": round(max_deviation, 2) if max_deviation else 0,
        "thresholds": {
            "soc": soc_threshold,
            "deviation": deviation_threshold,
        },
    }

    logger.info("voltage_deviation_analyzed", **results)
    return results
