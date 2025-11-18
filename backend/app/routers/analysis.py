"""BESS data analysis endpoints."""
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import pandas as pd
import numpy as np
from app.models.schemas import (
    BESSAnalysisRequest,
    BESSAnalysisResponse,
    AnomalyResult,
)
from app.services.database import get_db, BESSReading
from app.services.openai_service import OpenAIService, get_openai
from app.utils.metrics import record_anomaly

router = APIRouter(prefix="/analysis", tags=["analysis"])


@router.post("/detect-anomalies", response_model=BESSAnalysisResponse)
async def detect_anomalies(
    request: BESSAnalysisRequest,
    db: AsyncSession = Depends(get_db),
    openai: OpenAIService = Depends(get_openai),
) -> BESSAnalysisResponse:
    """
    Detect anomalies in BESS data.

    Analyzes:
    - Flat SOC periods during active current flow
    - Current limit violations
    - Voltage deviations
    - Temperature anomalies
    """
    # Build query
    query = select(BESSReading)

    if request.start_time:
        query = query.where(BESSReading.timestamp >= request.start_time)
    if request.end_time:
        query = query.where(BESSReading.timestamp <= request.end_time)

    # Execute query
    result = await db.execute(query)
    readings = result.scalars().all()

    if not readings:
        raise HTTPException(status_code=404, detail="No data found for the specified time range")

    # Convert to DataFrame
    df = pd.DataFrame([
        {
            "timestamp": r.timestamp,
            "bmu_total_current": r.bmu_total_current,
            "soc": r.soc,
            "rack_voltage_deviation_mv": r.rack_voltage_deviation_mv,
            "temperature": r.temperature,
        }
        for r in readings
    ])

    anomalies = []

    # 1. Detect flat SOC periods
    if "soc" in df.columns and "bmu_total_current" in df.columns:
        df["soc_diff"] = df["soc"].diff().abs()
        flat_soc_mask = (df["soc_diff"] < 0.1) & (df["bmu_total_current"].abs() > 10)
        flat_soc_periods = df[flat_soc_mask]

        for _, row in flat_soc_periods.iterrows():
            anomaly = AnomalyResult(
                timestamp=row["timestamp"],
                anomaly_type="flat_soc_during_current_flow",
                severity="medium",
                description=f"SOC remained flat at {row['soc']:.1f}% despite current of {row['bmu_total_current']:.1f}A",
                metrics={
                    "soc": row["soc"],
                    "current": row["bmu_total_current"],
                },
            )
            anomalies.append(anomaly)
            record_anomaly("medium")

    # 2. Detect high voltage deviations
    if "rack_voltage_deviation_mv" in df.columns:
        high_voltage_mask = df["rack_voltage_deviation_mv"] > 50
        high_voltage_periods = df[high_voltage_mask]

        for _, row in high_voltage_periods.iterrows():
            severity = "high" if row["rack_voltage_deviation_mv"] > 70 else "medium"
            anomaly = AnomalyResult(
                timestamp=row["timestamp"],
                anomaly_type="high_voltage_deviation",
                severity=severity,
                description=f"Voltage deviation of {row['rack_voltage_deviation_mv']:.1f}mV detected",
                metrics={
                    "voltage_deviation_mv": row["rack_voltage_deviation_mv"],
                    "soc": row["soc"],
                },
            )
            anomalies.append(anomaly)
            record_anomaly(severity)

    # 3. Detect temperature anomalies
    if "temperature" in df.columns:
        temp_mean = df["temperature"].mean()
        temp_std = df["temperature"].std()
        temp_threshold = temp_mean + 2 * temp_std

        high_temp_mask = df["temperature"] > temp_threshold
        high_temp_periods = df[high_temp_mask]

        for _, row in high_temp_periods.iterrows():
            anomaly = AnomalyResult(
                timestamp=row["timestamp"],
                anomaly_type="high_temperature",
                severity="high",
                description=f"Temperature of {row['temperature']:.1f}°C exceeds threshold",
                metrics={
                    "temperature": row["temperature"],
                    "threshold": temp_threshold,
                },
            )
            anomalies.append(anomaly)
            record_anomaly("high")

    # Generate summary
    summary = {
        "total_anomalies": len(anomalies),
        "by_type": {},
        "by_severity": {},
    }

    for anomaly in anomalies:
        # Count by type
        summary["by_type"][anomaly.anomaly_type] = summary["by_type"].get(anomaly.anomaly_type, 0) + 1
        # Count by severity
        summary["by_severity"][anomaly.severity] = summary["by_severity"].get(anomaly.severity, 0) + 1

    # Generate recommendations
    recommendations = []
    if summary["by_type"].get("flat_soc_during_current_flow", 0) > 10:
        recommendations.append("Calibrate SOC estimation algorithm - excessive flat periods detected")
    if summary["by_type"].get("high_voltage_deviation", 0) > 5:
        recommendations.append("Investigate cell imbalance - high voltage deviations detected")
    if summary["by_type"].get("high_temperature", 0) > 0:
        recommendations.append("Check cooling system - temperature anomalies detected")

    return BESSAnalysisResponse(
        analysis_type=request.analysis_type,
        timestamp=datetime.now(),
        data_points_analyzed=len(df),
        anomalies=anomalies[:100],  # Limit to 100 for response size
        summary=summary,
        recommendations=recommendations,
    )


@router.get("/current-status")
async def get_current_status(
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Get current BESS status based on latest readings."""
    # Get latest reading
    query = select(BESSReading).order_by(BESSReading.timestamp.desc()).limit(1)
    result = await db.execute(query)
    latest = result.scalar_one_or_none()

    if not latest:
        return {"status": "no_data", "message": "No readings available"}

    # Determine status
    status = "normal"
    warnings = []

    if latest.soc < 10:
        status = "warning"
        warnings.append("Low SOC")

    if latest.rack_voltage_deviation_mv and latest.rack_voltage_deviation_mv > 50:
        status = "warning"
        warnings.append("High voltage deviation")

    if latest.temperature and latest.temperature > 25:
        status = "caution"
        warnings.append("Elevated temperature")

    return {
        "status": status,
        "timestamp": latest.timestamp.isoformat(),
        "metrics": {
            "soc": latest.soc,
            "bmu_total_current": latest.bmu_total_current,
            "temperature": latest.temperature,
            "voltage_deviation_mv": latest.rack_voltage_deviation_mv,
        },
        "warnings": warnings,
    }
