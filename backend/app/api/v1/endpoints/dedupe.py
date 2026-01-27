from fastapi import APIRouter, HTTPException
import logging

from app.models import DedupeResponse, MergeRequest, MergeResponse
from app.services.entity_resolution_service import entity_resolution_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/run")
async def run_deduplication(limit: int = 1000):
    """
    Run entity resolution to find duplicate persons.

    - **limit**: Max number of persons to process
    """
    try:
        matches = entity_resolution_service.find_duplicates(limit=limit)

        # Categorize matches
        high_conf = [m for m in matches if m["confidence"] >= 0.9]
        medium_conf = [m for m in matches if 0.7 <= m["confidence"] < 0.9]
        low_conf = [m for m in matches if 0.5 <= m["confidence"] < 0.7]

        return DedupeResponse(
            total_matches=len(matches),
            high_confidence=len(high_conf),
            medium_confidence=len(medium_conf),
            low_confidence=len(low_conf),
            matches=matches[:50],  # Return top 50 matches
        )

    except Exception as e:
        logger.error(f"Deduplication failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/auto-merge")
async def auto_merge_duplicates():
    """Automatically merge high-confidence duplicates (>= 90%)."""
    try:
        # Find duplicates
        matches = entity_resolution_service.find_duplicates()

        # Auto-merge high confidence
        result = entity_resolution_service.auto_merge_duplicates(matches)

        return result

    except Exception as e:
        logger.error(f"Auto-merge failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/review")
async def get_matches_for_review(
    min_confidence: float = 0.5, max_confidence: float = 0.9
):
    """Get matches that need human review (between confidence thresholds)."""
    try:
        matches = entity_resolution_service.get_matches_for_review(
            min_confidence=min_confidence, max_confidence=max_confidence
        )

        return {"matches": matches, "count": len(matches)}

    except Exception as e:
        logger.error(f"Failed to get review matches: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/merge", response_model=MergeResponse)
async def confirm_merge(request: MergeRequest):
    """Manually confirm a merge of two persons."""
    try:
        success = entity_resolution_service.merge_persons(
            keep_id=request.keep_id,
            merge_id=request.merge_id,
            confidence=request.confidence,
            merge_reason="manual_confirmation",
        )

        return MergeResponse(
            success=success,
            message=f"Successfully merged {request.merge_id} into {request.keep_id}",
        )

    except Exception as e:
        logger.error(f"Merge failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
