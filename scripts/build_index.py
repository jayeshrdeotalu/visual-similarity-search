"""
Build index script - Index products from images on disk
"""
import os
import json
import argparse
import logging
from pathlib import Path
from tqdm import tqdm
from typing import List, Dict

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def load_product_metadata(metadata_file: str) -> Dict[str, dict]:
    """
    Load product metadata from JSON file
    
    Expected format:
    {
        "product_1": {
            "name": "Product Name",
            "description": "...",
            "image_path": "path/to/image.jpg",
            "price": 99.99,
            "category": "Category"
        }
    }
    """
    if not os.path.exists(metadata_file):
        logger.warning(f"Metadata file not found: {metadata_file}")
        return {}
    
    try:
        with open(metadata_file, "r") as f:
            metadata = json.load(f)
        logger.info(f"Loaded metadata for {len(metadata)} products")
        return metadata
    except Exception as e:
        logger.error(f"Failed to load metadata: {str(e)}")
        return {}


def discover_images(image_dir: str) -> Dict[str, str]:
    """
    Discover all images in a directory
    
    Returns:
        Dict mapping product_id to image path
    """
    image_dir = Path(image_dir)
    valid_formats = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
    images = {}
    
    if not image_dir.exists():
        logger.warning(f"Image directory not found: {image_dir}")
        return images
    
    for image_file in image_dir.rglob("*"):
        if image_file.suffix.lower() in valid_formats:
            # Use filename without extension as product_id
            product_id = image_file.stem
            images[product_id] = str(image_file)
    
    logger.info(f"Discovered {len(images)} images in {image_dir}")
    return images


def build_index(
    image_dir: str,
    metadata_file: str = None,
    clear_existing: bool = True,
    batch_size: int = 32
):
    """
    Build FAISS index from images
    
    Args:
        image_dir: Directory containing product images
        metadata_file: JSON file with product metadata
        clear_existing: Whether to clear existing index
        batch_size: Batch processing size
    """
    logger.info("=" * 60)
    logger.info("Visual Search - Index Builder")
    logger.info("=" * 60)
    
    try:
        # Import service
        from app.services.visual_search import get_visual_search_service
        from app.models.schemas import ProductMetadata
        
        # Initialize service
        logger.info("Initializing service...")
        service = get_visual_search_service()
        
        # Clear existing index if requested
        if clear_existing:
            logger.info("Clearing existing index...")
            service.faiss_index.clear()
            service.product_store.clear()
        
        # Load metadata
        metadata_dict = {}
        if metadata_file:
            metadata_dict = load_product_metadata(metadata_file)
        
        # Discover images
        logger.info(f"Scanning images in {image_dir}...")
        images = discover_images(image_dir)
        
        if not images:
            logger.warning("No images found!")
            return
        
        # Prepare products for indexing
        logger.info("Preparing products for indexing...")
        products = []
        
        for product_id, image_path in images.items():
            # Get metadata from file or use defaults
            product_data = metadata_dict.get(product_id, {})
            
            metadata = ProductMetadata(
                product_id=product_id,
                name=product_data.get("name", product_id),
                description=product_data.get("description"),
                image_path=image_path,
                image_url=product_data.get("image_url", f"/images/{product_id}.jpg"),
                price=product_data.get("price"),
                category=product_data.get("category"),
                tags=product_data.get("tags")
            )
            
            products.append({
                "product_id": product_id,
                "image_data": image_path,  # Can be path or bytes
                "metadata": metadata
            })
        
        # Index in batches
        logger.info(f"Indexing {len(products)} products...")
        
        for i in tqdm(range(0, len(products), batch_size), desc="Indexing batches"):
            batch = products[i:i+batch_size]
            try:
                service.index_products_batch(batch)
            except Exception as e:
                logger.error(f"Failed to index batch {i//batch_size + 1}: {str(e)}")
                continue
        
        # Print summary
        logger.info("=" * 60)
        logger.info("Index Building Complete!")
        logger.info("=" * 60)
        logger.info(f"Total products indexed: {service.faiss_index.indexed_count}")
        logger.info(f"Embedding dimension: {service.faiss_index.embedding_dim}")
        logger.info(f"Index file: {service.faiss_index.index_path}")
        logger.info("=" * 60)
    
    except Exception as e:
        logger.error(f"Index building failed: {str(e)}")
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build visual search index")
    parser.add_argument(
        "--image-dir",
        type=str,
        default="./data/images/gallery",
        help="Directory containing product images"
    )
    parser.add_argument(
        "--metadata-file",
        type=str,
        default=None,
        help="JSON file with product metadata"
    )
    parser.add_argument(
        "--clear",
        action="store_true",
        default=True,
        help="Clear existing index before building"
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=32,
        help="Batch processing size"
    )
    
    args = parser.parse_args()
    
    build_index(
        image_dir=args.image_dir,
        metadata_file=args.metadata_file,
        clear_existing=args.clear,
        batch_size=args.batch_size
    )
