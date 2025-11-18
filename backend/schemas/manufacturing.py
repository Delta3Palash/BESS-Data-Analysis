"""
Manufacturing schemas for BESS manufacturing process tracking
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class ManufacturingStageEnum(str, Enum):
    """Manufacturing stage types"""
    CELL_ASSEMBLY = "cell_assembly"
    MODULE_ASSEMBLY = "module_assembly"
    RACK_ASSEMBLY = "rack_assembly"
    INITIAL_TESTING = "initial_testing"
    QUALITY_CONTROL = "quality_control"
    CALIBRATION = "calibration"
    FINAL_INSPECTION = "final_inspection"
    PACKAGING = "packaging"
    SHIPPED = "shipped"


class StageStatus(str, Enum):
    """Status of a manufacturing stage"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    ON_HOLD = "on_hold"


class ManufacturingStageBase(BaseModel):
    """Base schema for manufacturing stage"""
    batch_id: str = Field(..., description="Production batch identifier")
    stage: ManufacturingStageEnum
    status: StageStatus = StageStatus.PENDING
    operator: Optional[str] = None
    notes: Optional[str] = None


class ManufacturingStageCreate(ManufacturingStageBase):
    """Schema for creating a manufacturing stage record"""
    pass


class ManufacturingStageUpdate(BaseModel):
    """Schema for updating a manufacturing stage"""
    status: Optional[StageStatus] = None
    operator: Optional[str] = None
    notes: Optional[str] = None
    completed_at: Optional[datetime] = None


class ManufacturingStage(ManufacturingStageBase):
    """Schema for manufacturing stage response"""
    id: int
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration_minutes: Optional[float] = None

    class Config:
        from_attributes = True


class ManufacturingStageList(BaseModel):
    """Schema for paginated manufacturing stages list"""
    items: List[ManufacturingStage]
    total: int
    page: int
    page_size: int
    total_pages: int


class ProductionBatchBase(BaseModel):
    """Base schema for production batch"""
    batch_number: str = Field(..., description="Unique batch number")
    product_type: str = Field(..., description="Product type/model")
    quantity: int = Field(..., gt=0, description="Number of units in batch")
    target_completion_date: Optional[datetime] = None


class ProductionBatchCreate(ProductionBatchBase):
    """Schema for creating a production batch"""
    pass


class ProductionBatch(ProductionBatchBase):
    """Schema for production batch response"""
    id: int
    created_at: datetime
    completed_at: Optional[datetime] = None
    current_stage: Optional[ManufacturingStageEnum] = None
    completion_percentage: float = 0.0

    class Config:
        from_attributes = True
