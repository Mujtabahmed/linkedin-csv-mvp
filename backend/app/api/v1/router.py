from fastapi import APIRouter

# Import endpoint routers (we'll create these files next)
from app.api.v1.endpoints import upload, dedupe, enrich, score, search, graph

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(upload.router, prefix="/upload", tags=["upload"])
api_router.include_router(dedupe.router, prefix="/dedupe", tags=["deduplication"])
api_router.include_router(enrich.router, prefix="/enrich", tags=["enrichment"])
api_router.include_router(score.router, prefix="/score", tags=["icp-scoring"])
api_router.include_router(search.router, prefix="/search", tags=["search"])
api_router.include_router(graph.router, prefix="/graph", tags=["graph"])
