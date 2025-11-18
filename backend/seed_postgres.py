#!/usr/bin/env python3
"""
Seed script to load CSV data into PostgreSQL.
Ingests both Task 1 (BMU/SBMU) and Task 2 (Rack) data.
"""
import pandas as pd
import logging
from datetime import datetime
from pathlib import Path
import sys

from database import get_db_context, init_db
from models import BMUMeasurement, SBMUMeasurement, RackMeasurement
from config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def parse_timestamp(ts_str: str) -> datetime:
    """Parse timestamp string to datetime object."""
    try:
        # Try common formats
        for fmt in ['%Y-%m-%d %H:%M:%S', '%d-%m-%Y %H:%M', '%Y-%m-%d %H:%M']:
            try:
                return datetime.strptime(ts_str, fmt)
            except ValueError:
                continue

        # Try pandas parser as fallback
        return pd.to_datetime(ts_str)
    except Exception as e:
        logger.warning(f"Could not parse timestamp '{ts_str}': {e}")
        return None


def load_task1_data(file_path: Path, batch_size: int = 500):
    """
    Load Task 1 CSV (BMU and SBMU measurements).

    Task 1 has 4,915 rows with BMU metrics and 12 SBMU columns per row.
    """
    logger.info(f"Loading Task 1 data from {file_path}...")

    if not file_path.exists():
        logger.error(f"File not found: {file_path}")
        return 0, 0

    # Read CSV
    df = pd.read_csv(file_path)
    logger.info(f"Loaded {len(df)} rows from Task 1 CSV")

    bmu_count = 0
    sbmu_count = 0

    with get_db_context() as db:
        batch_bmus = []
        batch_sbmus = []

        for idx, row in df.iterrows():
            # Parse timestamp
            timestamp = parse_timestamp(str(row['timestamp']))
            if timestamp is None:
                logger.warning(f"Skipping row {idx} - invalid timestamp")
                continue

            # Create BMU measurement
            bmu = BMUMeasurement(
                timestamp=timestamp,
                total_current=float(row['BMU1_total_current']) if pd.notna(row.get('BMU1_total_current')) else None,
                soc=float(row['BMU1_SOC']) if pd.notna(row.get('BMU1_SOC')) else None,
                max_charge_current=float(row['BMU1_max_charge_current']) if pd.notna(row.get('BMU1_max_charge_current')) else None,
                max_disch_current=float(row['BMU1_max_disch_current']) if pd.notna(row.get('BMU1_max_disch_current')) else None,
                max_cell_volt=float(row['BMU1_max_cell_volt']) if pd.notna(row.get('BMU1_max_cell_volt')) else None,
                min_cell_volt=float(row['BMU1_min_cell_volt']) if pd.notna(row.get('BMU1_min_cell_volt')) else None,
                max_cell_temp=float(row['BMU1_max_cell_temp']) if pd.notna(row.get('BMU1_max_cell_temp')) else None,
                min_cell_temp=float(row['BMU1_min_cell_temp']) if pd.notna(row.get('BMU1_min_cell_temp')) else None,
            )
            batch_bmus.append(bmu)

            # Process 12 SBMU measurements
            for sbmu_num in range(1, 13):
                sbmu_prefix = f'SBMU{sbmu_num}'

                # Check if SBMU data exists for this row
                charge_col = f'{sbmu_prefix}_max_allowed_charge_current'
                discharge_col = f'{sbmu_prefix}_max_allowed_discharge_current'
                current_col = f'{sbmu_prefix}_current'

                if charge_col in row or discharge_col in row or current_col in row:
                    sbmu = SBMUMeasurement(
                        timestamp=timestamp,
                        sbmu_number=sbmu_num,
                        max_allowed_charge_current=float(row[charge_col]) if pd.notna(row.get(charge_col)) else None,
                        max_allowed_discharge_current=float(row[discharge_col]) if pd.notna(row.get(discharge_col)) else None,
                        current=float(row[current_col]) if pd.notna(row.get(current_col)) else None,
                    )
                    batch_sbmus.append(sbmu)

            # Commit in batches
            if len(batch_bmus) >= batch_size:
                db.add_all(batch_bmus)
                db.flush()  # Flush to get IDs

                # Link SBMUs to BMUs
                for i, sbmu in enumerate(batch_sbmus):
                    bmu_idx = i // 12  # Each BMU has up to 12 SBMUs
                    if bmu_idx < len(batch_bmus):
                        sbmu.bmu_measurement_id = batch_bmus[bmu_idx].id

                db.add_all(batch_sbmus)
                db.commit()

                bmu_count += len(batch_bmus)
                sbmu_count += len(batch_sbmus)

                logger.info(f"Processed {bmu_count} BMU measurements, {sbmu_count} SBMU measurements...")

                batch_bmus = []
                batch_sbmus = []

        # Commit remaining
        if batch_bmus:
            db.add_all(batch_bmus)
            db.flush()

            for i, sbmu in enumerate(batch_sbmus):
                bmu_idx = i // 12
                if bmu_idx < len(batch_bmus):
                    sbmu.bmu_measurement_id = batch_bmus[bmu_idx].id

            db.add_all(batch_sbmus)
            db.commit()

            bmu_count += len(batch_bmus)
            sbmu_count += len(batch_sbmus)

    logger.info(f"Task 1 complete: {bmu_count} BMU measurements, {sbmu_count} SBMU measurements")
    return bmu_count, sbmu_count


def load_task2_data(file_path: Path, batch_size: int = 1000):
    """
    Load Task 2 CSV (Rack measurements).

    Task 2 has 78,425 rows of rack-level cell data.
    """
    logger.info(f"Loading Task 2 data from {file_path}...")

    if not file_path.exists():
        logger.error(f"File not found: {file_path}")
        return 0

    # Read CSV
    df = pd.read_csv(file_path)
    logger.info(f"Loaded {len(df)} rows from Task 2 CSV")

    rack_count = 0

    with get_db_context() as db:
        batch_racks = []

        for idx, row in df.iterrows():
            # Parse timestamp
            timestamp = parse_timestamp(str(row['timestamp']))
            if timestamp is None:
                logger.warning(f"Skipping row {idx} - invalid timestamp")
                continue

            # Create rack measurement
            rack = RackMeasurement(
                timestamp=timestamp,
                soc=float(row['SOC']) if pd.notna(row.get('SOC')) else None,
                rack_current=float(row['rack_current']) if pd.notna(row.get('rack_current')) else None,
                rack_max_temp=float(row['rack_max_temp']) if pd.notna(row.get('rack_max_temp')) else None,
                rack_min_temp=float(row['rack_min_temp']) if pd.notna(row.get('rack_min_temp')) else None,
                rack_avg_cell_volt=float(row['rack_avg_cell_volt']) if pd.notna(row.get('rack_avg_cell_volt')) else None,
                rack_max_cell_volt=float(row['rack_max_cell_volt']) if pd.notna(row.get('rack_max_cell_volt')) else None,
                rack_min_cell_volt=float(row['rack_min_cell_volt']) if pd.notna(row.get('rack_min_cell_volt')) else None,
                rack_voltage_deviation_mv=float(row['rack_voltage_deviation_mV']) if pd.notna(row.get('rack_voltage_deviation_mV')) else None,
            )
            batch_racks.append(rack)

            # Commit in batches
            if len(batch_racks) >= batch_size:
                db.add_all(batch_racks)
                db.commit()

                rack_count += len(batch_racks)
                logger.info(f"Processed {rack_count} rack measurements...")

                batch_racks = []

        # Commit remaining
        if batch_racks:
            db.add_all(batch_racks)
            db.commit()
            rack_count += len(batch_racks)

    logger.info(f"Task 2 complete: {rack_count} rack measurements")
    return rack_count


def main():
    """Main seeding function."""
    logger.info("Starting PostgreSQL seeding process...")

    # Initialize database (create tables if they don't exist)
    logger.info("Initializing database...")
    init_db()

    # Get absolute paths to CSV files
    task1_path = settings.get_absolute_data_path(settings.data_path_task1)
    task2_path = settings.get_absolute_data_path(settings.data_path_task2)

    logger.info(f"Task 1 CSV: {task1_path}")
    logger.info(f"Task 2 CSV: {task2_path}")

    # Load Task 1 data (BMU/SBMU)
    bmu_count, sbmu_count = load_task1_data(task1_path)

    # Load Task 2 data (Rack)
    rack_count = load_task2_data(task2_path)

    # Summary
    logger.info("=" * 60)
    logger.info("SEEDING COMPLETE!")
    logger.info(f"  BMU Measurements: {bmu_count}")
    logger.info(f"  SBMU Measurements: {sbmu_count}")
    logger.info(f"  Rack Measurements: {rack_count}")
    logger.info(f"  Total Records: {bmu_count + sbmu_count + rack_count}")
    logger.info("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.error(f"Seeding failed: {e}", exc_info=True)
        sys.exit(1)
