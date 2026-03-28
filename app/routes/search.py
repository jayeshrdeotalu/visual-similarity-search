"""
Search endpoints
"""
import logging
import time
from fastapi import APIRouter, File, UploadFile, Query, HTTPException
from app.config import DEFAULT_TOP_K, MAX_TOP_K, API_PREFIX
from app.models.schemas import SearchResponse
from app.services.visual_search import get_visual_search_service

router = APIRouter(prefix=API_PREFIX, tags=["search"])
logger = logging.getLogger(__name__)


@router.post("/search-by-image", response_model=SearchResponse)
async def search_by_image(
    file: UploadFile = File(...),
    top_k: int = Query(DEFAULT_TOP_K, ge=1, le=MAX_TOP_K, description="Number of results")
):
    """
    Search for visually similar products using image
    
    - **file**: Image file (JPG, PNG, WebP)
    - **top_k**: Number of results to return (1-50)
    
    Returns:
    - **results**: List of similar products with similarity scores
    - **query_time_ms**: Time taken to process search
    """
    start_time = time.time()
    
    try:
        # Validate file
        if not file.content_type.startswith("image/"):
            raise HTTPException(
                status_code=400,
                detail="Uploaded file must be an image"
            )
        
        # Read image data
        image_bytes = await file.read()
        
        if len(image_bytes) == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty"
            )
        
        # Perform search
        service = get_visual_search_service()
        results, query_time_ms = service.search_by_image(image_bytes, top_k)
        
        if not results:
            logger.warning("Search returned no results")
        
        return SearchResponse(
            success=True,
            query_time_ms=query_time_ms,
            results_count=len(results),
            results=results
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Search failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )


@router.post("/search-by-text")
async def search_by_text(
    query: str = Query(..., min_length=1, description="Text query"),
    top_k: int = Query(DEFAULT_TOP_K, ge=1, le=MAX_TOP_K)
):
    """
    Search for products using text (hybrid search)
    
    - **query**: Text description of products to find
    - **top_k**: Number of results to return
    
    Note: Requires CLIP model to support text encoding
    """
    start_time = time.time()
    
    try:
        service = get_visual_search_service()
        
        # Generate text embedding
        text_embedding = service.clip_model.encode_text(query)
        
        # Search FAISS index
        product_ids, similarity_scores = service.faiss_index.search(text_embedding, top_k)
        
        # Fetch product metadata
        results = []
        for product_id, score in zip(product_ids, similarity_scores):
            product_data = service.product_store.get_product(product_id)
            if product_data:
                from app.models.schemas import ProductSearchResult
                result = ProductSearchResult(
                    product_id=product_id,
                    name=product_data.get("name", "Unknown"),
                    description=product_data.get("description"),
                    image_url=product_data.get("image_url", ""),
                    price=product_data.get("price"),
                    similarity_score=float(score)
                )
                results.append(result)
        
        query_time_ms = (time.time() - start_time) * 1000
        
        return SearchResponse(
            success=True,
            query_time_ms=query_time_ms,
            results_count=len(results),
            results=results
        )
    
    except Exception as e:
        logger.error(f"Text search failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Text search failed: {str(e)}"
        )
