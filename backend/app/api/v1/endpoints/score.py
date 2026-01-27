from fastapi import APIRouter, HTTPException
from typing import Optional
import logging

from app.models import ScoringRequest, ScoringResponse, LeaderboardRequest, LeaderboardResponse
from app.services.icp_scoring_service import icp_scoring_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/calculate", response_model=ScoringResponse)
async def calculate_icp_scores(request: ScoringRequest):
    """
    Calculate ICP scores for persons.

    - **person_ids**: Specific person IDs to score (optional)
    - **limit**: Max number of persons to score
    """
    try:
        result = icp_scoring_service.score_persons(
            person_ids=request.person_ids, limit=request.limit
        )

        return result

    except Exception as e:
        logger.error(f"Scoring failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/leaderboard", response_model=LeaderboardResponse)
async def get_icp_leaderboard(
    tier: Optional[str] = None, min_score: float = 0, limit: int = 100
):
    """
    Get ICP leaderboard (top prospects).

    - **tier**: Filter by tier (A/B/C/D)
    - **min_score**: Minimum ICP score
    - **limit**: Max results
    """
    try:
        prospects = icp_scoring_service.get_leaderboard(
            tier=tier, min_score=min_score, limit=limit
        )

        return LeaderboardResponse(prospects=prospects, total_count=len(prospects))

    except Exception as e:
        logger.error(f"Leaderboard fetch failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
