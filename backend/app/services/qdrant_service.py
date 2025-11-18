"""Qdrant vector database service."""
import time
from typing import Optional
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from app.config import get_settings

settings = get_settings()


class QdrantService:
    """Qdrant vector database operations."""

    def __init__(self):
        self.client: Optional[QdrantClient] = None
        self.collection_name = settings.QDRANT_COLLECTION

    async def connect(self) -> None:
        """Establish Qdrant connection."""
        self.client = QdrantClient(
            host=settings.QDRANT_HOST,
            port=settings.QDRANT_PORT,
            api_key=settings.QDRANT_API_KEY,
            timeout=5,
        )
        await self._ensure_collection()

    async def _ensure_collection(self) -> None:
        """Create collection if it doesn't exist."""
        if not self.client:
            return

        try:
            collections = self.client.get_collections().collections
            exists = any(c.name == self.collection_name for c in collections)

            if not exists:
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=1536,  # OpenAI embedding dimension
                        distance=Distance.COSINE,
                    ),
                )
        except Exception:
            pass

    async def disconnect(self) -> None:
        """Close Qdrant connection."""
        if self.client:
            self.client.close()

    async def upsert_vectors(
        self, points: list[PointStruct]
    ) -> bool:
        """Insert or update vectors in the collection."""
        if not self.client:
            return False
        try:
            self.client.upsert(
                collection_name=self.collection_name,
                points=points,
            )
            return True
        except Exception:
            return False

    async def search(
        self, query_vector: list[float], limit: int = 10
    ) -> list[dict]:
        """Search for similar vectors."""
        if not self.client:
            return []
        try:
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=limit,
            )
            return [
                {"id": r.id, "score": r.score, "payload": r.payload}
                for r in results
            ]
        except Exception:
            return []

    async def check_health(self) -> tuple[bool, float, dict]:
        """
        Check Qdrant health.

        Returns:
            tuple: (is_healthy, latency_ms, details)
        """
        start = time.time()
        try:
            if not self.client:
                await self.connect()
            collections = self.client.get_collections()
            latency = (time.time() - start) * 1000
            return True, latency, {
                "collections_count": len(collections.collections),
                "collection_exists": any(
                    c.name == self.collection_name
                    for c in collections.collections
                ),
            }
        except Exception as e:
            latency = (time.time() - start) * 1000
            return False, latency, {"error": str(e)}


# Global Qdrant service instance
qdrant_service = QdrantService()


async def get_qdrant() -> QdrantService:
    """Dependency for getting Qdrant service."""
    return qdrant_service
