"""Pydantic models for request/response validation."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class HealthStatus(BaseModel):
    """Health check status model."""
    service: str
    status: str  # "healthy", "unhealthy", "degraded"
    latency_ms: float
    details: Optional[dict] = None


class HealthCheckResponse(BaseModel):
    """Overall health check response."""
    status: str
    timestamp: datetime
    services: list[HealthStatus]
    version: str


class BESSDataPoint(BaseModel):
    """Single BESS data point."""
    timestamp: datetime
    bmu_total_current: float = Field(..., description="BMU1 total current in Amps")
    soc: float = Field(..., ge=0, le=100, description="State of Charge percentage")
    rack_voltage_deviation_mv: Optional[float] = Field(None, description="Voltage deviation in mV")
    temperature: Optional[float] = None


class BESSAnalysisRequest(BaseModel):
    """Request for BESS data analysis."""
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    analysis_type: str = Field(..., description="Type of analysis: anomaly_detection, soc_trend, current_imbalance")
    parameters: Optional[dict] = None


class AnomalyResult(BaseModel):
    """Anomaly detection result."""
    timestamp: datetime
    anomaly_type: str
    severity: str  # "low", "medium", "high", "critical"
    description: str
    metrics: dict


class BESSAnalysisResponse(BaseModel):
    """Response with analysis results."""
    analysis_type: str
    timestamp: datetime
    data_points_analyzed: int
    anomalies: list[AnomalyResult]
    summary: dict
    recommendations: list[str]


class DataQueryRequest(BaseModel):
    """Request for querying BESS data."""
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    limit: int = Field(default=1000, ge=1, le=10000)
    offset: int = Field(default=0, ge=0)
    filters: Optional[dict] = None


class DataQueryResponse(BaseModel):
    """Response with queried data."""
    total_count: int
    returned_count: int
    data: list[dict]


class MetricsSnapshot(BaseModel):
    """API metrics snapshot."""
    endpoint: str
    method: str
    status_code: int
    duration_ms: float
    timestamp: datetime
