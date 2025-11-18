"""BESS data models."""
from sqlalchemy import Column, Integer, Float, DateTime, String, Index
from datetime import datetime
from ..database import Base


class BESSData(Base):
    """BESS operational data model (Task 1)."""

    __tablename__ = "bess_data"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)

    # BMU1 Data
    bmu1_total_current = Column(Float)
    soc = Column(Float, index=True)
    charge_current_limit = Column(Float)
    discharge_current_limit = Column(Float)

    # SBMU Currents (1-12)
    sbmu1_current = Column(Float)
    sbmu2_current = Column(Float)
    sbmu3_current = Column(Float)
    sbmu4_current = Column(Float)
    sbmu5_current = Column(Float)
    sbmu6_current = Column(Float)
    sbmu7_current = Column(Float)
    sbmu8_current = Column(Float)
    sbmu9_current = Column(Float)
    sbmu10_current = Column(Float)
    sbmu11_current = Column(Float)
    sbmu12_current = Column(Float)

    # SBMU Limits
    sbmu1_charge_limit = Column(Float)
    sbmu1_discharge_limit = Column(Float)
    sbmu2_charge_limit = Column(Float)
    sbmu2_discharge_limit = Column(Float)
    sbmu3_charge_limit = Column(Float)
    sbmu3_discharge_limit = Column(Float)
    sbmu4_charge_limit = Column(Float)
    sbmu4_discharge_limit = Column(Float)
    sbmu5_charge_limit = Column(Float)
    sbmu5_discharge_limit = Column(Float)
    sbmu6_charge_limit = Column(Float)
    sbmu6_discharge_limit = Column(Float)
    sbmu7_charge_limit = Column(Float)
    sbmu7_discharge_limit = Column(Float)
    sbmu8_charge_limit = Column(Float)
    sbmu8_discharge_limit = Column(Float)
    sbmu9_charge_limit = Column(Float)
    sbmu9_discharge_limit = Column(Float)
    sbmu10_charge_limit = Column(Float)
    sbmu10_discharge_limit = Column(Float)
    sbmu11_charge_limit = Column(Float)
    sbmu11_discharge_limit = Column(Float)
    sbmu12_charge_limit = Column(Float)
    sbmu12_discharge_limit = Column(Float)

    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index('idx_timestamp_soc', 'timestamp', 'soc'),
    )


class WarningData(Base):
    """BESS warning data model (Task 2)."""

    __tablename__ = "warning_data"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)

    soc = Column(Float, index=True)
    rack_current = Column(Float)
    rack_avg_temp = Column(Float)
    rack_max_temp = Column(Float)
    rack_min_temp = Column(Float)
    max_cell_voltage = Column(Float)
    min_cell_voltage = Column(Float)
    voltage_deviation = Column(Float, index=True)

    # Computed fields
    warning_triggered = Column(Integer, default=0, index=True)  # 1 if warning triggered

    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index('idx_warning_soc_deviation', 'warning_triggered', 'soc', 'voltage_deviation'),
    )
