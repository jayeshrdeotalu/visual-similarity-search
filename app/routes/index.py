"""
Index management endpoints
"""
import logging
import os
from fastapi import APIRouter, HTTPException
from app.config import API_PREFIX, FAISS_INDEX_PATH
from app.models.schemas import IndexStatusResponse
from app.services.visual_search import get_visual_search_service

router = APIRouter(prefix=API_PREFIX, tags=["index"])
logger = logging.getLogger(__name__)


@router.get("/index/status", response_model=IndexStatusResponse)
async def index_status():
    """
    Get current index status and statistics
    """
    try:
        service = get_visual_search_service()
        
        # Check if index file exists
        index_file_exists = os.path.exists(FAISS_INDEX_PATH)
        index_file_size = None
        
        if index_file_exists:
            index_file_size = os.path.getsize(FAISS_INDEX_PATH) / (1024 * 1024)  # MB
        
        return IndexStatusResponse(
            success=True,
            status="ready",
            indexed_products=service.faiss_index.indexed_count,
            index_file_exists=index_file_exists,
            index_file_size_mb=index_file_size
        )
    
    except Exception as e:
        logger.error(f"Failed to get index status: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get index status: {str(e)}"
        )


@router.post("/index/rebuild")
async def rebuild_index(clear_existing: bool = True):
    """
    Rebuild the entire FAISS index
    
    - **clear_existing**: Whether to clear existing index before rebuild
    
    Warning: This operation can take time for large datasets
    """
    try:
        service = get_visual_search_service()
        service.rebuild_index(clear_existing)
        
        return {
            "success": True,
            "message": "Index rebuilt successfully",
            "indexed_products": service.faiss_index.indexed_count
        }
    
    except Exception as e:
        logger.error(f"Failed to rebuild index: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to rebuild index: {str(e)}"
        )


@router.post("/index/clear")
async def clear_index():
    """
    Clear the entire index (WARNING: This deletes all indexed embeddings)
    """
    try:
        service = get_visual_search_service()
        service.faiss_index.clear()
        service.product_store.clear()
        
        return {
            "success": True,
            "message": "Index cleared successfully"
        }
    
    except Exception as e:
        logger.error(f"Failed to clear index: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to clear index: {str(e)}"
        )


@router.get("/index/stats")
async def index_stats():
    """
    Get detailed index statistics
    """
    try:
        service = get_visual_search_service()
        stats = service.get_stats()
        
        return {
            "success": True,
            "stats": stats
        }
    
    except Exception as e:
        logger.error(f"Failed to get stats: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get stats: {str(e)}"
        )
