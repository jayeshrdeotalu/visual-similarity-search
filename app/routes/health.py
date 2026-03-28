"""
Health and status endpoints
"""
import logging
from fastapi import APIRouter
from app.config import APP_NAME, APP_VERSION
from app.models.schemas import HealthResponse
from app.services.visual_search import get_visual_search_service

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint
    """
    try:
        service = get_visual_search_service()
        return HealthResponse(
            status="healthy",
            version=APP_VERSION,
            model_loaded=service.clip_model is not None,
            index_loaded=service.faiss_index is not None
        )
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return HealthResponse(
            status="unhealthy",
            version=APP_VERSION,
            model_loaded=False,
            index_loaded=False
        )


@router.get("/")
async def root():
    """
    Root endpoint with API information
    """
    return {
        "name": APP_NAME,
        "version": APP_VERSION,
        "status": "ready",
        "endpoints": {
            "health": "/health",
            "search": "/api/v1/search-by-image",
            "add_product": "/api/v1/products/add",
            "remove_product": "/api/v1/products/remove",
            "rebuild_index": "/api/v1/index/rebuild",
            "index_status": "/api/v1/index/status"
        }
    }
