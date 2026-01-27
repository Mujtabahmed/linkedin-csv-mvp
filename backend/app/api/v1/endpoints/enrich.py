from fastapi import APIRouter, HTTPException
import logging

from app.models import EnrichmentRequest, EnrichmentResponse
from app.services.enrichment_service import enrichment_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/persons", response_model=EnrichmentResponse)
async def enrich_persons(request: EnrichmentRequest):
    """
    Enrich persons by parsing job titles with LLM.

    - **person_ids**: Specific person IDs to enrich (optional)
    - **limit**: Max number of persons to enrich
    """
    try:
        result = enrichment_service.enrich_persons(
            person_ids=request.person_ids, limit=request.limit
        )

        return result

    except Exception as e:
        logger.error(f"Enrichment failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/companies", response_model=EnrichmentResponse)
async def enrich_companies(company_ids: list[str] = None, limit: int = 50):
    """
    Enrich companies with industry, size, etc.

    - **company_ids**: Specific company IDs to enrich (optional)
    - **limit**: Max number of companies to enrich
    """
    try:
        result = enrichment_service.enrich_companies(
            company_ids=company_ids, limit=limit
        )

        return result

    except Exception as e:
        logger.error(f"Company enrichment failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
