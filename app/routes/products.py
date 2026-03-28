"""
Product management endpoints
"""
import logging
from fastapi import APIRouter, File, UploadFile, HTTPException
from app.config import API_PREFIX
from app.models.schemas import (
    AddProductRequest, RemoveProductRequest, ProductMetadata
)
from app.services.visual_search import get_visual_search_service

router = APIRouter(prefix=API_PREFIX, tags=["products"])
logger = logging.getLogger(__name__)


@router.post("/products/add")
async def add_product(
    product_id: str,
    file: UploadFile = File(...),
    name: str = None,
    description: str = None,
    price: float = None,
    category: str = None
):
    """
    Add a product with its image to the search index
    
    - **product_id**: Unique product identifier
    - **file**: Product image
    - **name**: Product name
    - **description**: Product description
    - **price**: Product price
    - **category**: Product category
    """
    try:
        # Validate file
        if not file.content_type.startswith("image/"):
            raise HTTPException(
                status_code=400,
                detail="File must be an image"
            )
        
        # Read image
        image_bytes = await file.read()
        
        if len(image_bytes) == 0:
            raise HTTPException(
                status_code=400,
                detail="Image file is empty"
            )
        
        # Create product metadata
        product_metadata = ProductMetadata(
            product_id=product_id,
            name=name or product_id,
            description=description,
            image_url=f"/images/{product_id}.jpg",
            price=price,
            category=category
        )
        
        # Index product
        service = get_visual_search_service()
        service.index_product_image(product_id, image_bytes, product_metadata)
        
        return {
            "success": True,
            "message": f"Product {product_id} added successfully",
            "product_id": product_id
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to add product: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to add product: {str(e)}"
        )


@router.post("/products/remove")
async def remove_product(request: RemoveProductRequest):
    """
    Remove a product from the search index
    
    - **product_id**: Product to remove
    """
    try:
        service = get_visual_search_service()
        removed = service.remove_product(request.product_id)
        
        if not removed:
            raise HTTPException(
                status_code=404,
                detail=f"Product {request.product_id} not found"
            )
        
        return {
            "success": True,
            "message": f"Product {request.product_id} removed successfully",
            "product_id": request.product_id
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to remove product: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to remove product: {str(e)}"
        )


@router.post("/products/batch-add")
async def batch_add_products(files: list[UploadFile] = File(...)):
    """
    Add multiple products in batch
    
    - **files**: List of image files
    """
    try:
        if not files:
            raise HTTPException(
                status_code=400,
                detail="No files provided"
            )
        
        products = []
        
        for idx, file in enumerate(files):
            if not file.content_type.startswith("image/"):
                logger.warning(f"Skipping non-image file: {file.filename}")
                continue
            
            image_bytes = await file.read()
            
            if len(image_bytes) == 0:
                logger.warning(f"Skipping empty file: {file.filename}")
                continue
            
            # Create product ID from filename
            product_id = file.filename.rsplit(".", 1)[0]
            
            # Create metadata
            metadata = ProductMetadata(
                product_id=product_id,
                name=product_id.replace("_", " "),
                image_url=f"/images/{product_id}.jpg"
            )
            
            products.append({
                "product_id": product_id,
                "image_data": image_bytes,
                "metadata": metadata
            })
        
        if not products:
            raise HTTPException(
                status_code=400,
                detail="No valid image files provided"
            )
        
        # Batch index
        service = get_visual_search_service()
        service.index_products_batch(products)
        
        return {
            "success": True,
            "message": f"Added {len(products)} products",
            "added_count": len(products)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Batch add failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Batch add failed: {str(e)}"
        )
