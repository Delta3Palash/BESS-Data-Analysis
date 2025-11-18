#!/usr/bin/env python3
"""
Seed script to load rack measurement data into Qdrant for vector search.
Uses the PostgreSQL database as source and generates embeddings.
"""
import logging
from datetime import datetime
import sys

from database import get_db_context
from models import RackMeasurement
from qdrant_setup import qdrant_manager
from config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def load_rack_data_to_qdrant(batch_size: int = 100, limit: int = None):
    """
    Load rack measurements from PostgreSQL into Qdrant.

    Args:
        batch_size: Number of records to process per batch
        limit: Optional limit on number of records to load (for testing)
    """
    logger.info("Starting Qdrant seeding process...")

    # Check if Qdrant is available
    if not qdrant_manager.is_available():
        logger.error("Qdrant is not available. Please start Qdrant server first.")
        logger.error(f"Expected Qdrant at: {settings.qdrant_host}:{settings.qdrant_port}")
        return 0

    # Create collection if it doesn't exist
    logger.info("Setting up Qdrant collection...")
    if not qdrant_manager.create_collection():
        logger.error("Failed to create Qdrant collection")
        return 0

    # Get rack measurements from database
    logger.info("Loading rack measurements from PostgreSQL...")
    with get_db_context() as db:
        query = db.query(RackMeasurement).order_by(RackMeasurement.timestamp)

        if limit:
            query = query.limit(limit)
            logger.info(f"Loading first {limit} records for testing...")

        rack_measurements = query.all()
        total_count = len(rack_measurements)

        logger.info(f"Found {total_count} rack measurements in database")

        if total_count == 0:
            logger.warning("No rack measurements found in database!")
            logger.warning("Please run 'python seed_postgres.py' first to load data.")
            return 0

    # Convert to dictionaries for Qdrant
    logger.info("Preparing data for Qdrant...")
    cell_data_list = []

    for rack in rack_measurements:
        cell_data = {
            'id': rack.id,
            'timestamp': rack.timestamp.isoformat() if rack.timestamp else None,
            'soc': rack.soc,
            'rack_current': rack.rack_current,
            'rack_max_temp': rack.rack_max_temp,
            'rack_min_temp': rack.rack_min_temp,
            'rack_avg_cell_volt': rack.rack_avg_cell_volt,
            'rack_max_cell_volt': rack.rack_max_cell_volt,
            'rack_min_cell_volt': rack.rack_min_cell_volt,
            'rack_voltage_deviation_mv': rack.rack_voltage_deviation_mv,
            'is_warning': rack.is_warning_condition,
        }
        cell_data_list.append(cell_data)

    # Batch upload to Qdrant
    logger.info(f"Uploading {len(cell_data_list)} records to Qdrant...")
    qdrant_manager.batch_upsert_cell_data(cell_data_list, batch_size=batch_size)

    # Get collection info
    info = qdrant_manager.get_collection_info()
    if info:
        logger.info("=" * 60)
        logger.info("QDRANT SEEDING COMPLETE!")
        logger.info(f"  Collection: {info['name']}")
        logger.info(f"  Points: {info['points_count']}")
        logger.info(f"  Vectors: {info['vectors_count']}")
        logger.info(f"  Status: {info['status']}")
        logger.info("=" * 60)

    return total_count


def test_vector_search():
    """Run a test search to verify the setup works."""
    logger.info("\nRunning test search...")

    test_queries = [
        "high voltage deviation with good state of charge",
        "low temperature conditions",
        "warning conditions",
        "high state of charge",
    ]

    for query in test_queries:
        logger.info(f"\nSearching: '{query}'")
        results = qdrant_manager.search_cells(query, limit=3)

        if results:
            logger.info(f"  Found {len(results)} results:")
            for i, result in enumerate(results, 1):
                logger.info(f"    {i}. Score: {result['score']:.4f}")
                logger.info(f"       Text: {result['data'].get('text_representation', 'N/A')[:100]}...")
        else:
            logger.info("  No results found")


def main():
    """Main seeding function."""
    import argparse

    parser = argparse.ArgumentParser(description='Seed Qdrant with BESS cell data')
    parser.add_argument(
        '--limit',
        type=int,
        default=None,
        help='Limit number of records to load (for testing)'
    )
    parser.add_argument(
        '--batch-size',
        type=int,
        default=100,
        help='Batch size for uploads (default: 100)'
    )
    parser.add_argument(
        '--test',
        action='store_true',
        help='Run test searches after seeding'
    )

    args = parser.parse_args()

    # Load data
    count = load_rack_data_to_qdrant(
        batch_size=args.batch_size,
        limit=args.limit
    )

    # Run test searches if requested
    if args.test and count > 0:
        test_vector_search()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("\nSeeding interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Seeding failed: {e}", exc_info=True)
        sys.exit(1)
