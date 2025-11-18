"""
Pydantic schemas for API request/response validation.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


# Response Schemas

class BMUMeasurementResponse(BaseModel):
    """BMU measurement response schema."""
    id: int
    timestamp: datetime
    total_current: Optional[float] = None
    soc: Optional[float] = None
    max_charge_current: Optional[float] = None
    max_disch_current: Optional[float] = None
    max_cell_volt: Optional[float] = None
    min_cell_volt: Optional[float] = None
    max_cell_temp: Optional[float] = None
    min_cell_temp: Optional[float] = None

    class Config:
        from_attributes = True


class SBMUMeasurementResponse(BaseModel):
    """SBMU measurement response schema."""
    id: int
    bmu_measurement_id: int
    timestamp: datetime
    sbmu_number: int
    max_allowed_charge_current: Optional[float] = None
    max_allowed_discharge_current: Optional[float] = None
    current: Optional[float] = None

    class Config:
        from_attributes = True


class RackMeasurementResponse(BaseModel):
    """Rack measurement response schema."""
    id: int
    timestamp: datetime
    soc: Optional[float] = None
    rack_current: Optional[float] = None
    rack_max_temp: Optional[float] = None
    rack_min_temp: Optional[float] = None
    rack_avg_cell_volt: Optional[float] = None
    rack_max_cell_volt: Optional[float] = None
    rack_min_cell_volt: Optional[float] = None
    rack_voltage_deviation_mv: Optional[float] = None
    is_warning: bool = Field(default=False, description="Warning condition indicator")

    class Config:
        from_attributes = True

    @classmethod
    def from_orm(cls, obj):
        """Custom ORM conversion to include computed properties."""
        data = {
            'id': obj.id,
            'timestamp': obj.timestamp,
            'soc': obj.soc,
            'rack_current': obj.rack_current,
            'rack_max_temp': obj.rack_max_temp,
            'rack_min_temp': obj.rack_min_temp,
            'rack_avg_cell_volt': obj.rack_avg_cell_volt,
            'rack_max_cell_volt': obj.rack_max_cell_volt,
            'rack_min_cell_volt': obj.rack_min_cell_volt,
            'rack_voltage_deviation_mv': obj.rack_voltage_deviation_mv,
            'is_warning': obj.is_warning_condition,
        }
        return cls(**data)


# Request Schemas

class RackMeasurementCreate(BaseModel):
    """Schema for creating rack measurements."""
    timestamp: datetime
    soc: Optional[float] = None
    rack_current: Optional[float] = None
    rack_max_temp: Optional[float] = None
    rack_min_temp: Optional[float] = None
    rack_avg_cell_volt: Optional[float] = None
    rack_max_cell_volt: Optional[float] = None
    rack_min_cell_volt: Optional[float] = None
    rack_voltage_deviation_mv: Optional[float] = None


class RackMeasurementUpdate(BaseModel):
    """Schema for updating rack measurements."""
    timestamp: Optional[datetime] = None
    soc: Optional[float] = None
    rack_current: Optional[float] = None
    rack_max_temp: Optional[float] = None
    rack_min_temp: Optional[float] = None
    rack_avg_cell_volt: Optional[float] = None
    rack_max_cell_volt: Optional[float] = None
    rack_min_cell_volt: Optional[float] = None
    rack_voltage_deviation_mv: Optional[float] = None


# Search Schemas

class VectorSearchRequest(BaseModel):
    """Schema for vector search requests."""
    query: str = Field(..., description="Natural language search query")
    limit: int = Field(default=10, ge=1, le=100, description="Maximum number of results")
    score_threshold: float = Field(default=0.0, ge=0.0, le=1.0, description="Minimum similarity score")
    soc_min: Optional[float] = Field(default=None, description="Minimum SOC filter")
    soc_max: Optional[float] = Field(default=None, description="Maximum SOC filter")


class VectorSearchResult(BaseModel):
    """Schema for vector search results."""
    id: int
    score: float
    data: dict


# Analytics Schemas

class TimeRangeQuery(BaseModel):
    """Schema for time-based queries."""
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    limit: int = Field(default=100, ge=1, le=10000)


class AggregateStats(BaseModel):
    """Schema for aggregate statistics."""
    count: int
    avg_soc: Optional[float] = None
    min_soc: Optional[float] = None
    max_soc: Optional[float] = None
    avg_voltage_deviation: Optional[float] = None
    max_voltage_deviation: Optional[float] = None
    avg_temperature: Optional[float] = None
    warning_count: int = 0


class PaginatedResponse(BaseModel):
    """Generic paginated response."""
    items: List[RackMeasurementResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


# Health Check

class HealthCheckResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: datetime
    database: str
    qdrant: str
    version: str = "1.0.0"
