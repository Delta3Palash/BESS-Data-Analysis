"""
Manufacturing service layer for BESS manufacturing process tracking
"""
from typing import List, Optional
from datetime import datetime
import math
from backend.schemas.manufacturing import (
    ManufacturingStage,
    ManufacturingStageCreate,
    ManufacturingStageUpdate,
    ManufacturingStageList,
    ManufacturingStageEnum,
    StageStatus,
    ProductionBatch,
    ProductionBatchCreate
)


class ManufacturingService:
    """Service for managing manufacturing stages and batches"""

    def __init__(self):
        # In-memory storage (replace with database in production)
        self._stages: List[dict] = []
        self._batches: List[dict] = []
        self._stage_id_counter = 1
        self._batch_id_counter = 1

        # Initialize with sample data
        self._initialize_sample_data()

    def _initialize_sample_data(self):
        """Initialize with sample manufacturing data"""
        sample_batches = [
            {"batch_number": "BATCH-2024-001", "product_type": "BESS-720V-200Ah", "quantity": 10},
            {"batch_number": "BATCH-2024-002", "product_type": "BESS-720V-300Ah", "quantity": 5},
            {"batch_number": "BATCH-2024-003", "product_type": "BESS-1000V-200Ah", "quantity": 8},
        ]

        for batch_data in sample_batches:
            batch = {
                "id": self._batch_id_counter,
                **batch_data,
                "created_at": datetime.utcnow(),
                "completed_at": None,
                "current_stage": ManufacturingStageEnum.CELL_ASSEMBLY,
                "completion_percentage": 0.0,
                "target_completion_date": None
            }
            self._batches.append(batch)

            # Create sample stages for each batch
            stages_data = [
                (ManufacturingStageEnum.CELL_ASSEMBLY, StageStatus.COMPLETED, "John Doe", 120),
                (ManufacturingStageEnum.MODULE_ASSEMBLY, StageStatus.COMPLETED, "Jane Smith", 180),
                (ManufacturingStageEnum.RACK_ASSEMBLY, StageStatus.IN_PROGRESS, "Bob Wilson", None),
                (ManufacturingStageEnum.INITIAL_TESTING, StageStatus.PENDING, None, None),
                (ManufacturingStageEnum.QUALITY_CONTROL, StageStatus.PENDING, None, None),
            ]

            for stage_type, status, operator, duration in stages_data:
                stage = {
                    "id": self._stage_id_counter,
                    "batch_id": batch_data["batch_number"],
                    "stage": stage_type,
                    "status": status,
                    "operator": operator,
                    "notes": None,
                    "created_at": datetime.utcnow(),
                    "started_at": datetime.utcnow() if status != StageStatus.PENDING else None,
                    "completed_at": datetime.utcnow() if status == StageStatus.COMPLETED else None,
                    "duration_minutes": duration
                }
                self._stages.append(stage)
                self._stage_id_counter += 1

            self._batch_id_counter += 1

    def create_manufacturing_stage(self, stage: ManufacturingStageCreate) -> ManufacturingStage:
        """Create a new manufacturing stage record"""
        new_stage = {
            "id": self._stage_id_counter,
            **stage.model_dump(),
            "created_at": datetime.utcnow(),
            "started_at": None,
            "completed_at": None,
            "duration_minutes": None
        }
        self._stages.append(new_stage)
        self._stage_id_counter += 1
        return ManufacturingStage(**new_stage)

    def get_manufacturing_stage(self, stage_id: int) -> Optional[ManufacturingStage]:
        """Get a manufacturing stage by ID"""
        for stage in self._stages:
            if stage["id"] == stage_id:
                return ManufacturingStage(**stage)
        return None

    def list_manufacturing_stages(
        self,
        page: int = 1,
        page_size: int = 10,
        batch_id: Optional[str] = None,
        stage: Optional[ManufacturingStageEnum] = None,
        status: Optional[StageStatus] = None
    ) -> ManufacturingStageList:
        """List manufacturing stages with pagination and filtering"""
        # Filter stages
        filtered_stages = self._stages.copy()

        if batch_id:
            filtered_stages = [s for s in filtered_stages if s["batch_id"] == batch_id]

        if stage:
            filtered_stages = [s for s in filtered_stages if s["stage"] == stage]

        if status:
            filtered_stages = [s for s in filtered_stages if s["status"] == status]

        # Sort by created_at descending
        filtered_stages.sort(key=lambda x: x["created_at"], reverse=True)

        # Calculate pagination
        total = len(filtered_stages)
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size

        # Get page items
        page_items = filtered_stages[start_idx:end_idx]

        return ManufacturingStageList(
            items=[ManufacturingStage(**s) for s in page_items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )

    def update_manufacturing_stage(
        self,
        stage_id: int,
        updates: ManufacturingStageUpdate
    ) -> Optional[ManufacturingStage]:
        """Update a manufacturing stage"""
        for stage in self._stages:
            if stage["id"] == stage_id:
                update_data = updates.model_dump(exclude_unset=True)

                # Handle status transitions
                if "status" in update_data:
                    new_status = update_data["status"]
                    if new_status == StageStatus.IN_PROGRESS and not stage["started_at"]:
                        stage["started_at"] = datetime.utcnow()
                    elif new_status == StageStatus.COMPLETED and not stage["completed_at"]:
                        stage["completed_at"] = datetime.utcnow()
                        if stage["started_at"]:
                            duration = (stage["completed_at"] - stage["started_at"]).total_seconds() / 60
                            stage["duration_minutes"] = duration

                stage.update(update_data)
                return ManufacturingStage(**stage)
        return None

    def create_production_batch(self, batch: ProductionBatchCreate) -> ProductionBatch:
        """Create a new production batch"""
        new_batch = {
            "id": self._batch_id_counter,
            **batch.model_dump(),
            "created_at": datetime.utcnow(),
            "completed_at": None,
            "current_stage": ManufacturingStageEnum.CELL_ASSEMBLY,
            "completion_percentage": 0.0
        }
        self._batches.append(new_batch)
        self._batch_id_counter += 1
        return ProductionBatch(**new_batch)

    def get_production_batch(self, batch_id: int) -> Optional[ProductionBatch]:
        """Get a production batch by ID"""
        for batch in self._batches:
            if batch["id"] == batch_id:
                return ProductionBatch(**batch)
        return None

    def list_production_batches(self) -> List[ProductionBatch]:
        """List all production batches"""
        return [ProductionBatch(**b) for b in self._batches]


# Global instance
manufacturing_service = ManufacturingService()
