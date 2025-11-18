"""
Simulator service layer for BESS simulation and testing
"""
from typing import List, Optional
from datetime import datetime
import math
from backend.schemas.simulator import (
    SimulationConfig,
    SimulationConfigCreate,
    SimulationRun,
    SimulationRunCreate,
    SimulationRunUpdate,
    SimulationRunList,
    SimulationType,
    SimulationStatus,
    SimulationResult,
    SimulationResultCreate
)


class SimulatorService:
    """Service for managing BESS simulations"""

    def __init__(self):
        # In-memory storage (replace with database in production)
        self._configs: List[dict] = []
        self._runs: List[dict] = []
        self._results: List[dict] = []
        self._config_id_counter = 1
        self._run_id_counter = 1
        self._result_id_counter = 1

        # Initialize with sample data
        self._initialize_sample_data()

    def _initialize_sample_data(self):
        """Initialize with sample simulation data"""
        # Sample configurations
        sample_configs = [
            {
                "name": "Charge-Discharge Cycle Test",
                "simulation_type": SimulationType.CHARGE_DISCHARGE,
                "description": "Standard charge-discharge cycle simulation",
                "duration_hours": 24.0,
                "time_step_seconds": 1,
                "initial_soc": 50.0,
                "ambient_temperature": 25.0,
                "parameters": {"charge_rate": 0.5, "discharge_rate": 1.0}
            },
            {
                "name": "Fault Detection Scenario",
                "simulation_type": SimulationType.FAULT_DETECTION,
                "description": "Simulate various fault conditions",
                "duration_hours": 12.0,
                "time_step_seconds": 1,
                "initial_soc": 60.0,
                "ambient_temperature": 30.0,
                "parameters": {"fault_types": ["current_imbalance", "voltage_deviation"]}
            },
            {
                "name": "Thermal Analysis",
                "simulation_type": SimulationType.THERMAL_ANALYSIS,
                "description": "Temperature behavior under load",
                "duration_hours": 48.0,
                "time_step_seconds": 5,
                "initial_soc": 80.0,
                "ambient_temperature": 35.0,
                "parameters": {"max_load": 1500.0}
            }
        ]

        for config_data in sample_configs:
            config = {
                "id": self._config_id_counter,
                **config_data,
                "created_at": datetime.utcnow()
            }
            self._configs.append(config)

            # Create sample runs for each config
            for i in range(3):
                status_list = [SimulationStatus.COMPLETED, SimulationStatus.RUNNING, SimulationStatus.FAILED]
                status = status_list[i % 3]

                run = {
                    "id": self._run_id_counter,
                    "config_id": config["id"],
                    "status": status,
                    "progress_percentage": 100.0 if status == SimulationStatus.COMPLETED else (50.0 if status == SimulationStatus.RUNNING else 25.0),
                    "created_at": datetime.utcnow(),
                    "started_at": datetime.utcnow(),
                    "completed_at": datetime.utcnow() if status == SimulationStatus.COMPLETED else None,
                    "execution_time_seconds": 3600.0 if status == SimulationStatus.COMPLETED else None,
                    "error_message": "Simulation diverged" if status == SimulationStatus.FAILED else None,
                    "notes": f"Run #{i+1} for {config_data['name']}"
                }
                self._runs.append(run)

                # Create results for completed runs
                if status == SimulationStatus.COMPLETED:
                    result = {
                        "id": self._result_id_counter,
                        "run_id": run["id"],
                        "metrics": {
                            "avg_soc": 55.5,
                            "max_temperature": 42.3,
                            "energy_throughput": 1200.5,
                            "efficiency": 94.2
                        },
                        "warnings": ["Temperature exceeded 40°C at t=3600s", "SOC dropped below 15%"],
                        "anomalies_detected": 2,
                        "created_at": datetime.utcnow(),
                        "summary": "Simulation completed successfully with 2 minor warnings"
                    }
                    self._results.append(result)
                    self._result_id_counter += 1

                self._run_id_counter += 1

            self._config_id_counter += 1

    def create_simulation_config(self, config: SimulationConfigCreate) -> SimulationConfig:
        """Create a new simulation configuration"""
        new_config = {
            "id": self._config_id_counter,
            **config.model_dump(),
            "created_at": datetime.utcnow()
        }
        self._configs.append(new_config)
        self._config_id_counter += 1
        return SimulationConfig(**new_config)

    def get_simulation_config(self, config_id: int) -> Optional[SimulationConfig]:
        """Get a simulation configuration by ID"""
        for config in self._configs:
            if config["id"] == config_id:
                return SimulationConfig(**config)
        return None

    def list_simulation_configs(
        self,
        simulation_type: Optional[SimulationType] = None
    ) -> List[SimulationConfig]:
        """List simulation configurations with optional filtering"""
        configs = self._configs.copy()

        if simulation_type:
            configs = [c for c in configs if c["simulation_type"] == simulation_type]

        return [SimulationConfig(**c) for c in configs]

    def create_simulation_run(self, run: SimulationRunCreate) -> Optional[SimulationRun]:
        """Create a new simulation run"""
        # Verify config exists
        config_exists = any(c["id"] == run.config_id for c in self._configs)
        if not config_exists:
            return None

        new_run = {
            "id": self._run_id_counter,
            "config_id": run.config_id,
            "status": SimulationStatus.QUEUED,
            "progress_percentage": 0.0,
            "created_at": datetime.utcnow(),
            "started_at": None,
            "completed_at": None,
            "execution_time_seconds": None,
            "error_message": None,
            "notes": run.notes
        }
        self._runs.append(new_run)
        self._run_id_counter += 1
        return SimulationRun(**new_run)

    def get_simulation_run(self, run_id: int) -> Optional[SimulationRun]:
        """Get a simulation run by ID"""
        for run in self._runs:
            if run["id"] == run_id:
                return SimulationRun(**run)
        return None

    def list_simulation_runs(
        self,
        page: int = 1,
        page_size: int = 10,
        config_id: Optional[int] = None,
        status: Optional[SimulationStatus] = None,
        simulation_type: Optional[SimulationType] = None
    ) -> SimulationRunList:
        """List simulation runs with pagination and filtering"""
        # Filter runs
        filtered_runs = self._runs.copy()

        if config_id:
            filtered_runs = [r for r in filtered_runs if r["config_id"] == config_id]

        if status:
            filtered_runs = [r for r in filtered_runs if r["status"] == status]

        if simulation_type:
            # Filter by simulation type through config
            config_ids = [c["id"] for c in self._configs if c["simulation_type"] == simulation_type]
            filtered_runs = [r for r in filtered_runs if r["config_id"] in config_ids]

        # Sort by created_at descending
        filtered_runs.sort(key=lambda x: x["created_at"], reverse=True)

        # Calculate pagination
        total = len(filtered_runs)
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size

        # Get page items
        page_items = filtered_runs[start_idx:end_idx]

        return SimulationRunList(
            items=[SimulationRun(**r) for r in page_items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )

    def update_simulation_run(
        self,
        run_id: int,
        updates: SimulationRunUpdate
    ) -> Optional[SimulationRun]:
        """Update a simulation run"""
        for run in self._runs:
            if run["id"] == run_id:
                update_data = updates.model_dump(exclude_unset=True)

                # Handle status transitions
                if "status" in update_data:
                    new_status = update_data["status"]
                    if new_status == SimulationStatus.RUNNING and not run["started_at"]:
                        run["started_at"] = datetime.utcnow()
                    elif new_status in [SimulationStatus.COMPLETED, SimulationStatus.FAILED] and not run["completed_at"]:
                        run["completed_at"] = datetime.utcnow()
                        if run["started_at"]:
                            duration = (run["completed_at"] - run["started_at"]).total_seconds()
                            run["execution_time_seconds"] = duration

                run.update(update_data)
                return SimulationRun(**run)
        return None

    def create_simulation_result(self, result: SimulationResultCreate) -> Optional[SimulationResult]:
        """Create simulation results"""
        # Verify run exists
        run_exists = any(r["id"] == result.run_id for r in self._runs)
        if not run_exists:
            return None

        new_result = {
            "id": self._result_id_counter,
            **result.model_dump(),
            "created_at": datetime.utcnow(),
            "summary": None
        }
        self._results.append(new_result)
        self._result_id_counter += 1
        return SimulationResult(**new_result)

    def get_simulation_result(self, run_id: int) -> Optional[SimulationResult]:
        """Get simulation results for a run"""
        for result in self._results:
            if result["run_id"] == run_id:
                return SimulationResult(**result)
        return None


# Global instance
simulator_service = SimulatorService()
