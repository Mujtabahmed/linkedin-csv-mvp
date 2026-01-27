from fastapi import APIRouter, HTTPException
from typing import Optional
import logging

from app.models import IntroductionPathRequest, IntroductionPathResponse
from app.db.neo4j_client import neo4j_client

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/intro-path", response_model=IntroductionPathResponse)
async def find_introduction_path(request: IntroductionPathRequest):
    """
    Find paths to introduce to someone at a target company.

    - **team_member_email**: Your email
    - **target_company**: Company you want intro to
    - **max_hops**: Max degrees of separation (default 2)
    """
    try:
        paths = neo4j_client.find_introduction_path(
            team_member_email=request.team_member_email,
            target_company=request.target_company,
            max_hops=request.max_hops,
        )

        return IntroductionPathResponse(paths=paths, total_paths=len(paths))

    except Exception as e:
        logger.error(f"Introduction path search failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/person/{person_id}")
async def get_person_with_connections(person_id: str):
    """Get person details with their connections (1-hop neighborhood)."""
    try:
        person = neo4j_client.get_person_by_id(person_id)

        if not person:
            raise HTTPException(status_code=404, detail="Person not found")

        # Get person's network (could add this method to neo4j_client)
        return {"person": person}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get person: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/company/{company_name}/people")
async def get_company_employees(company_name: str):
    """Get all people working at a specific company."""
    try:
        persons = neo4j_client.get_persons_by_company(company_name)

        return {"company": company_name, "persons": persons, "count": len(persons)}

    except Exception as e:
        logger.error(f"Failed to get company employees: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def get_statistics():
    """Get overall statistics about the graph."""
    try:
        from app.db.cypher_queries import GET_STATS

        result = neo4j_client.execute_cypher(GET_STATS)

        if result:
            stats = result[0]
            return {
                "total_people": stats.get("total_people", 0),
                "total_companies": stats.get("total_companies", 0),
                "total_team_members": stats.get("total_team_members", 0),
                "avg_icp_score": stats.get("avg_icp_score", 0),
                "tier_a_count": stats.get("tier_a_count", 0),
                "tier_b_count": stats.get("tier_b_count", 0),
                "tier_c_count": stats.get("tier_c_count", 0),
                "tier_d_count": stats.get("tier_d_count", 0),
            }
        else:
            return {"error": "No statistics available"}

    except Exception as e:
        logger.error(f"Failed to get statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))
