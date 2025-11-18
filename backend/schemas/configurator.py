"""
Configurator schemas for BESS configuration management
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class BatteryConfigBase(BaseModel):
    """Base schema for battery configuration"""
    name: str = Field(..., description="Configuration name")
    nominal_voltage: float = Field(..., gt=0, description="Nominal voltage in V")
    capacity: float = Field(..., gt=0, description="Capacity in Ah")
    min_soc: float = Field(default=10.0, ge=0, le=100, description="Minimum SOC %")
    max_soc: float = Field(default=90.0, ge=0, le=100, description="Maximum SOC %")
    max_charge_current: float = Field(..., gt=0, description="Max charge current in A")
    max_discharge_current: float = Field(..., gt=0, description="Max discharge current in A")


class BatteryConfigCreate(BatteryConfigBase):
    """Schema for creating a new battery configuration"""
    pass


class BatteryConfigUpdate(BaseModel):
    """Schema for updating battery configuration"""
    name: Optional[str] = None
    nominal_voltage: Optional[float] = Field(None, gt=0)
    capacity: Optional[float] = Field(None, gt=0)
    min_soc: Optional[float] = Field(None, ge=0, le=100)
    max_soc: Optional[float] = Field(None, ge=0, le=100)
    max_charge_current: Optional[float] = Field(None, gt=0)
    max_discharge_current: Optional[float] = Field(None, gt=0)


class BatteryConfig(BatteryConfigBase):
    """Schema for battery configuration response"""
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    is_active: bool = True

    class Config:
        from_attributes = True


class SystemParametersBase(BaseModel):
    """Base schema for system parameters"""
    voltage_deviation_threshold: float = Field(default=50.0, gt=0, description="Voltage deviation threshold in mV")
    temperature_max: float = Field(default=45.0, description="Maximum temperature in °C")
    temperature_min: float = Field(default=-10.0, description="Minimum temperature in °C")
    current_imbalance_threshold: float = Field(default=5.0, gt=0, description="Current imbalance threshold in %")


class SystemParametersCreate(SystemParametersBase):
    """Schema for creating system parameters"""
    config_id: int


class SystemParameters(SystemParametersBase):
    """Schema for system parameters response"""
    id: int
    config_id: int
    created_at: datetime

    class Config:
        from_attributes = True
