from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
import sys

from app.config.settings import settings
from app.db.neo4j_client import neo4j_client
from app.db.postgres_client import postgres_client

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="LinkedIn Connection Graph & ICP Matching System API",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize connections and create indexes on startup."""
    logger.info("Starting up LinkedIn ICP Matching System...")

    try:
        # Create Neo4j indexes for better performance
        neo4j_client.create_indexes()
        logger.info("Neo4j indexes created successfully")

    except Exception as e:
        logger.error(f"Failed to initialize: {e}")


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Close database connections on shutdown."""
    logger.info("Shutting down...")
    neo4j_client.close()
    postgres_client.close()


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "LinkedIn ICP Matching System API",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/health",
    }


# Exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)},
    )


# Import and include routers (we'll create these next)
from app.api.v1.router import api_router

app.include_router(api_router, prefix="/api/v1")

logger.info(f"{settings.APP_NAME} is ready!")
