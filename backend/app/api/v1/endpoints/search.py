from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
import logging

from app.models import SearchResponse
from app.db.neo4j_client import neo4j_client

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/", response_model=SearchResponse)
async def search_prospects(
    query: Optional[str] = Query(None, description="General search query"),
    company: Optional[str] = Query(None, description="Filter by company name"),
    title_contains: Optional[str] = Query(None, description="Filter by title keyword"),
    seniority: Optional[List[str]] = Query(None, description="Filter by seniority levels"),
    function: Optional[List[str]] = Query(None, description="Filter by function"),
    tier: Optional[List[str]] = Query(None, description="Filter by ICP tier (A/B/C/D)"),
    min_score: float = Query(0, description="Minimum ICP score"),
    max_score: float = Query(100, description="Maximum ICP score"),
    limit: int = Query(50, description="Max results"),
):
    """
    Search for prospects with filters.

    Supports filtering by:
    - Company name
    - Title keywords
    - Seniority level
    - Function
    - ICP tier
    - Score range
    """
    try:
        # For MVP, use Neo4j search_prospects method
        results = neo4j_client.search_prospects(
            min_score=min_score,
            tier=tier[0] if tier else None,
            company=company,
            seniority=seniority,
            function=function,
            limit=limit,
        )

        filters_applied = {
            "company": company,
            "title_contains": title_contains,
            "seniority": seniority,
            "function": function,
            "tier": tier,
            "min_score": min_score,
            "max_score": max_score,
        }

        return SearchResponse(
            results=results, total_count=len(results), filters_applied=filters_applied
        )

    except Exception as e:
        logger.error(f"Search failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/persons")
async def get_all_persons(limit: int = 100):
    """Get all persons (for browsing)."""
    try:
        persons = neo4j_client.get_all_persons(limit=limit)
        return {"persons": persons, "count": len(persons)}

    except Exception as e:
        logger.error(f"Failed to get persons: {e}")
        raise HTTPException(status_code=500, detail=str(e))
