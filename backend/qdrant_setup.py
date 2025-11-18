"""
Qdrant vector database setup and utilities.
"""
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    Range,
    MatchValue,
)
from typing import List, Dict, Any, Optional
import logging
import numpy as np
from sentence_transformers import SentenceTransformer

from config import settings

logger = logging.getLogger(__name__)


class QdrantManager:
    """Manages Qdrant collection and operations for BESS cell data."""

    def __init__(self):
        """Initialize Qdrant client and embedding model."""
        try:
            self.client = QdrantClient(
                host=settings.qdrant_host,
                port=settings.qdrant_port,
                timeout=60.0,
            )
            logger.info(f"Connected to Qdrant at {settings.qdrant_host}:{settings.qdrant_port}")
        except Exception as e:
            logger.warning(f"Could not connect to Qdrant: {e}")
            logger.warning("Vector search will not be available. Make sure Qdrant is running.")
            self.client = None

        # Initialize embedding model (lightweight, fast model)
        # Using all-MiniLM-L6-v2: 384 dimensions, good for semantic similarity
        self.embedding_model = None
        self.collection_name = settings.qdrant_collection_name

    def _get_embedding_model(self):
        """Lazy load the embedding model."""
        if self.embedding_model is None:
            logger.info("Loading embedding model (sentence-transformers/all-MiniLM-L6-v2)...")
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info("Embedding model loaded successfully")
        return self.embedding_model

    def is_available(self) -> bool:
        """Check if Qdrant is available."""
        return self.client is not None

    def create_collection(self) -> bool:
        """Create Qdrant collection for BESS cell data."""
        if not self.is_available():
            logger.warning("Qdrant not available, skipping collection creation")
            return False

        try:
            # Check if collection already exists
            collections = self.client.get_collections().collections
            collection_names = [c.name for c in collections]

            if self.collection_name in collection_names:
                logger.info(f"Collection '{self.collection_name}' already exists")
                return True

            # Create new collection
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=settings.qdrant_vector_size,
                    distance=Distance.COSINE,
                ),
            )
            logger.info(f"Created collection '{self.collection_name}'")
            return True

        except Exception as e:
            logger.error(f"Error creating collection: {e}")
            return False

    def delete_collection(self) -> bool:
        """Delete the collection. USE WITH CAUTION!"""
        if not self.is_available():
            return False

        try:
            self.client.delete_collection(collection_name=self.collection_name)
            logger.info(f"Deleted collection '{self.collection_name}'")
            return True
        except Exception as e:
            logger.error(f"Error deleting collection: {e}")
            return False

    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding vector for text."""
        model = self._get_embedding_model()
        embedding = model.encode(text, convert_to_numpy=True)
        return embedding.tolist()

    def create_cell_text_representation(self, cell_data: Dict[str, Any]) -> str:
        """
        Create a text representation of cell data for embedding.
        This combines key metrics into a searchable text format.
        """
        parts = []

        # Timestamp
        if cell_data.get('timestamp'):
            parts.append(f"Time: {cell_data['timestamp']}")

        # SOC
        if cell_data.get('soc') is not None:
            parts.append(f"SOC: {cell_data['soc']:.1f}%")

        # Current
        if cell_data.get('rack_current') is not None:
            parts.append(f"Current: {cell_data['rack_current']:.2f}A")

        # Temperature
        if cell_data.get('rack_max_temp') is not None:
            parts.append(f"Max temp: {cell_data['rack_max_temp']:.1f}°C")
        if cell_data.get('rack_min_temp') is not None:
            parts.append(f"Min temp: {cell_data['rack_min_temp']:.1f}°C")

        # Voltage
        if cell_data.get('rack_avg_cell_volt') is not None:
            parts.append(f"Avg voltage: {cell_data['rack_avg_cell_volt']:.3f}V")
        if cell_data.get('rack_voltage_deviation_mv') is not None:
            parts.append(f"Voltage deviation: {cell_data['rack_voltage_deviation_mv']:.1f}mV")

        # Warning condition
        soc = cell_data.get('soc', 0)
        voltage_dev = cell_data.get('rack_voltage_deviation_mv', 0)
        if soc >= 10 and voltage_dev >= 50:
            parts.append("WARNING: High voltage deviation with sufficient SOC")

        return " | ".join(parts)

    def upsert_cell_data(
        self,
        cell_id: int,
        cell_data: Dict[str, Any],
        batch: bool = False
    ) -> bool:
        """
        Insert or update cell data in Qdrant.

        Args:
            cell_id: Unique ID for the cell measurement
            cell_data: Dictionary with cell measurement data
            batch: If True, doesn't upload immediately (for batch operations)
        """
        if not self.is_available():
            return False

        try:
            # Generate text representation and embedding
            text = self.create_cell_text_representation(cell_data)
            embedding = self.generate_embedding(text)

            # Create point
            point = PointStruct(
                id=cell_id,
                vector=embedding,
                payload={
                    "text_representation": text,
                    **cell_data
                }
            )

            # Upload to Qdrant
            if not batch:
                self.client.upsert(
                    collection_name=self.collection_name,
                    points=[point]
                )

            return True

        except Exception as e:
            logger.error(f"Error upserting cell data {cell_id}: {e}")
            return False

    def batch_upsert_cell_data(self, cells: List[Dict[str, Any]], batch_size: int = 100):
        """
        Batch insert cell data into Qdrant.

        Args:
            cells: List of cell data dictionaries (must include 'id' field)
            batch_size: Number of points to upload per batch
        """
        if not self.is_available():
            logger.warning("Qdrant not available, skipping batch upsert")
            return

        total = len(cells)
        logger.info(f"Starting batch upsert of {total} cells...")

        for i in range(0, total, batch_size):
            batch = cells[i:i + batch_size]
            points = []

            for cell_data in batch:
                try:
                    text = self.create_cell_text_representation(cell_data)
                    embedding = self.generate_embedding(text)

                    point = PointStruct(
                        id=cell_data['id'],
                        vector=embedding,
                        payload={
                            "text_representation": text,
                            **{k: v for k, v in cell_data.items() if k != 'id'}
                        }
                    )
                    points.append(point)

                except Exception as e:
                    logger.error(f"Error processing cell {cell_data.get('id')}: {e}")
                    continue

            # Upload batch
            if points:
                try:
                    self.client.upsert(
                        collection_name=self.collection_name,
                        points=points
                    )
                    logger.info(f"Uploaded batch {i // batch_size + 1}/{(total + batch_size - 1) // batch_size} ({len(points)} points)")
                except Exception as e:
                    logger.error(f"Error uploading batch: {e}")

        logger.info(f"Batch upsert complete!")

    def search_cells(
        self,
        query: str,
        limit: int = 10,
        score_threshold: float = 0.0,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for cells using semantic similarity.

        Args:
            query: Natural language search query
            limit: Maximum number of results
            score_threshold: Minimum similarity score (0-1)
            filters: Optional filters (e.g., {"soc": {"gte": 10}})

        Returns:
            List of matching cell data with scores
        """
        if not self.is_available():
            logger.warning("Qdrant not available")
            return []

        try:
            # Generate query embedding
            query_embedding = self.generate_embedding(query)

            # Build filter if provided
            search_filter = None
            if filters:
                conditions = []
                for field, condition in filters.items():
                    if isinstance(condition, dict):
                        if 'gte' in condition or 'lte' in condition:
                            conditions.append(
                                FieldCondition(
                                    key=field,
                                    range=Range(
                                        gte=condition.get('gte'),
                                        lte=condition.get('lte'),
                                    )
                                )
                            )
                        elif 'eq' in condition:
                            conditions.append(
                                FieldCondition(
                                    key=field,
                                    match=MatchValue(value=condition['eq'])
                                )
                            )

                if conditions:
                    search_filter = Filter(must=conditions)

            # Search
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=limit,
                score_threshold=score_threshold,
                query_filter=search_filter,
            )

            # Format results
            formatted_results = []
            for result in results:
                formatted_results.append({
                    "id": result.id,
                    "score": result.score,
                    "data": result.payload
                })

            return formatted_results

        except Exception as e:
            logger.error(f"Error searching cells: {e}")
            return []

    def get_collection_info(self) -> Optional[Dict[str, Any]]:
        """Get information about the collection."""
        if not self.is_available():
            return None

        try:
            info = self.client.get_collection(collection_name=self.collection_name)
            return {
                "name": self.collection_name,
                "vectors_count": info.vectors_count,
                "points_count": info.points_count,
                "status": info.status,
            }
        except Exception as e:
            logger.error(f"Error getting collection info: {e}")
            return None


# Global instance
qdrant_manager = QdrantManager()
