"""
API endpoints for vector search using Qdrant.
"""
from fastapi import APIRouter, HTTPException
from typing import List

from qdrant_setup import qdrant_manager
from schemas import VectorSearchRequest, VectorSearchResult

router = APIRouter(prefix="/search", tags=["search"])


@router.post("/vector", response_model=List[VectorSearchResult])
def vector_search(request: VectorSearchRequest):
    """
    Perform semantic vector search on cell measurements.

    Uses natural language queries to find similar measurements.

    Example queries:
    - "high voltage deviation with good state of charge"
    - "low temperature conditions"
    - "warning conditions in December"
    - "measurements with high current"

    **Note**: Requires Qdrant to be running and data to be seeded.
    Run `python seed_qdrant.py` first.
    """
    if not qdrant_manager.is_available():
        raise HTTPException(
            status_code=503,
            detail="Vector search is not available. Qdrant service is not running."
        )

    # Build filters
    filters = {}
    if request.soc_min is not None or request.soc_max is not None:
        filters['soc'] = {}
        if request.soc_min is not None:
            filters['soc']['gte'] = request.soc_min
        if request.soc_max is not None:
            filters['soc']['lte'] = request.soc_max

    # Perform search
    results = qdrant_manager.search_cells(
        query=request.query,
        limit=request.limit,
        score_threshold=request.score_threshold,
        filters=filters if filters else None
    )

    return [VectorSearchResult(**r) for r in results]


@router.get("/collection-info")
def get_collection_info():
    """
    Get information about the Qdrant collection.

    Returns collection status, point count, and configuration.
    """
    if not qdrant_manager.is_available():
        raise HTTPException(
            status_code=503,
            detail="Vector search is not available. Qdrant service is not running."
        )

    info = qdrant_manager.get_collection_info()

    if not info:
        raise HTTPException(
            status_code=404,
            detail="Collection not found. Run 'python seed_qdrant.py' to create it."
        )

    return info
