"""
Simulator schemas for BESS simulation and testing
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class SimulationType(str, Enum):
    """Types of simulations"""
    CHARGE_DISCHARGE = "charge_discharge"
    FAULT_DETECTION = "fault_detection"
    THERMAL_ANALYSIS = "thermal_analysis"
    DEGRADATION = "degradation"
    LOAD_PROFILE = "load_profile"
    OPTIMIZATION = "optimization"


class SimulationStatus(str, Enum):
    """Status of a simulation"""
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class SimulationConfigBase(BaseModel):
    """Base schema for simulation configuration"""
    name: str = Field(..., description="Simulation name")
    simulation_type: SimulationType
    description: Optional[str] = None
    duration_hours: float = Field(..., gt=0, description="Simulation duration in hours")
    time_step_seconds: int = Field(default=1, gt=0, description="Time step in seconds")
    initial_soc: float = Field(default=50.0, ge=0, le=100, description="Initial SOC %")
    ambient_temperature: float = Field(default=25.0, description="Ambient temperature in °C")


class SimulationConfigCreate(SimulationConfigBase):
    """Schema for creating a simulation configuration"""
    parameters: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional simulation parameters")


class SimulationConfig(SimulationConfigBase):
    """Schema for simulation configuration response"""
    id: int
    created_at: datetime
    parameters: Dict[str, Any] = Field(default_factory=dict)

    class Config:
        from_attributes = True


class SimulationRunBase(BaseModel):
    """Base schema for simulation run"""
    config_id: int
    status: SimulationStatus = SimulationStatus.QUEUED
    progress_percentage: float = Field(default=0.0, ge=0, le=100)


class SimulationRunCreate(BaseModel):
    """Schema for creating a simulation run"""
    config_id: int
    notes: Optional[str] = None


class SimulationRunUpdate(BaseModel):
    """Schema for updating a simulation run"""
    status: Optional[SimulationStatus] = None
    progress_percentage: Optional[float] = Field(None, ge=0, le=100)
    error_message: Optional[str] = None


class SimulationRun(SimulationRunBase):
    """Schema for simulation run response"""
    id: int
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    execution_time_seconds: Optional[float] = None
    error_message: Optional[str] = None
    notes: Optional[str] = None

    class Config:
        from_attributes = True


class SimulationRunList(BaseModel):
    """Schema for paginated simulation runs list"""
    items: List[SimulationRun]
    total: int
    page: int
    page_size: int
    total_pages: int


class SimulationResultBase(BaseModel):
    """Base schema for simulation results"""
    run_id: int
    metrics: Dict[str, Any] = Field(default_factory=dict, description="Simulation metrics")
    warnings: List[str] = Field(default_factory=list, description="Warnings generated during simulation")
    anomalies_detected: int = Field(default=0, ge=0, description="Number of anomalies detected")


class SimulationResultCreate(SimulationResultBase):
    """Schema for creating simulation results"""
    pass


class SimulationResult(SimulationResultBase):
    """Schema for simulation result response"""
    id: int
    created_at: datetime
    summary: Optional[str] = None

    class Config:
        from_attributes = True
