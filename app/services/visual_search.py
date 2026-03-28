"""
Visual search service (main business logic)
"""
import time
import torch
import numpy as np
from typing import List, Dict, Tuple
import logging

from app.config import (
    CLIP_MODEL_NAME, DEVICE, FAISS_INDEX_PATH, 
    PRODUCT_MAPPING_PATH, DEFAULT_TOP_K, IMAGE_SIZE
)
from ml.embedding import get_clip_model
from ml.index import get_faiss_index
from app.utils.image_processor import get_image_processor
from app.utils.product_store import get_product_store
from app.models.schemas import ProductSearchResult, ProductMetadata

logger = logging.getLogger(__name__)


class VisualSearchService:
    """
    Main visual search service combining CLIP, FAISS, and product metadata
    """
    
    def __init__(self):
        """Initialize the service"""
        self.clip_model = None
        self.faiss_index = None
        self.image_processor = None
        self.product_store = None
        self.is_initialized = False
    
    def initialize(self) -> None:
        """Initialize all components"""
        if self.is_initialized:
            return
        
        logger.info("Initializing Visual Search Service...")
        
        try:
            # Initialize components
            self.clip_model = get_clip_model(CLIP_MODEL_NAME, DEVICE)
            embedding_dim = self.clip_model.get_embedding_dim()
            
            self.faiss_index = get_faiss_index(embedding_dim, FAISS_INDEX_PATH)
            self.image_processor = get_image_processor(IMAGE_SIZE)
            self.product_store = get_product_store()
            
            self.is_initialized = True
            logger.info("✓ Visual Search Service initialized successfully")
            logger.info(f"  CLIP Model: {CLIP_MODEL_NAME}")
            logger.info(f"  Device: {DEVICE}")
            logger.info(f"  Indexed Products: {self.faiss_index.indexed_count}")
            
        except Exception as e:
            logger.error(f"✗ Failed to initialize service: {str(e)}")
            raise
    
    def search_by_image(
        self, 
        image_data,
        top_k: int = DEFAULT_TOP_K
    ) -> Tuple[List[ProductSearchResult], float]:
        """
        Search for products visually similar to input image
        
        Args:
            image_data: Image as file path, bytes, or PIL Image
            top_k: Number of results to return
            
        Returns:
            Tuple of (search_results, query_time_ms)
        """
        if not self.is_initialized:
            self.initialize()
        
        start_time = time.time()
        
        try:
            # Preprocess image
            image_tensor = self.image_processor.preprocess(image_data)
            
            # Move to device
            if DEVICE == "cuda":
                image_tensor = image_tensor.to(DEVICE)
            
            # Generate embedding
            embedding = self.clip_model.encode_image(image_tensor)
            embedding_np = embedding.cpu().numpy().astype("float32")
            
            # Search FAISS index
            product_ids, similarity_scores = self.faiss_index.search(embedding_np, top_k)
            
            # Fetch product metadata
            results = []
            for product_id, score in zip(product_ids, similarity_scores):
                product_data = self.product_store.get_product(product_id)
                if product_data:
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
            return results, query_time_ms
        
        except Exception as e:
            logger.error(f"Search failed: {str(e)}")
            raise
    
    def index_product_image(
        self,
        product_id: str,
        image_data,
        product_metadata: ProductMetadata
    ) -> None:
        """
        Add a product with its image to the index
        
        Args:
            product_id: Product identifier
            image_data: Image data (path, bytes, or PIL Image)
            product_metadata: Product metadata
        """
        if not self.is_initialized:
            self.initialize()
        
        try:
            # Check if product already indexed
            if self.faiss_index.reverse_mapping.get(product_id) is not None:
                logger.warning(f"Product {product_id} already indexed. Updating...")
                self.faiss_index.remove_product(product_id)
            
            # Preprocess image
            image_tensor = self.image_processor.preprocess(image_data)
            
            if DEVICE == "cuda":
                image_tensor = image_tensor.to(DEVICE)
            
            # Generate embedding
            embedding = self.clip_model.encode_image(image_tensor)
            embedding_np = embedding.cpu().numpy().astype("float32")
            
            # Add to FAISS index
            self.faiss_index.add_embedding(embedding_np, product_id)
            
            # Store product metadata
            self.product_store.add_product(product_metadata)
            
            # Save index
            self.faiss_index.save()
            
            logger.info(f"✓ Indexed product: {product_id}")
        
        except Exception as e:
            logger.error(f"Failed to index product {product_id}: {str(e)}")
            raise
    
    def index_products_batch(
        self,
        products: List[Dict]
    ) -> None:
        """
        Index multiple products in batch
        
        Args:
            products: List of dicts with keys: product_id, image_data, metadata
        """
        if not self.is_initialized:
            self.initialize()
        
        embeddings = []
        product_ids = []
        metadatas = []
        
        try:
            logger.info(f"Processing batch of {len(products)} products...")
            
            # Generate embeddings for all products
            for product in products:
                try:
                    product_id = product["product_id"]
                    image_data = product["image_data"]
                    metadata = product["metadata"]
                    
                    # Preprocess image
                    image_tensor = self.image_processor.preprocess(image_data)
                    
                    if DEVICE == "cuda":
                        image_tensor = image_tensor.to(DEVICE)
                    
                    # Generate embedding
                    embedding = self.clip_model.encode_image(image_tensor)
                    embedding_np = embedding.cpu().numpy().astype("float32")[0]
                    
                    embeddings.append(embedding_np)
                    product_ids.append(product_id)
                    metadatas.append(metadata)
                    
                except Exception as e:
                    logger.warning(f"Failed to process product {product.get('product_id')}: {str(e)}")
                    continue
            
            if embeddings:
                # Remove products that might already exist
                for pid in product_ids:
                    if self.faiss_index.reverse_mapping.get(pid) is not None:
                        self.faiss_index.remove_product(pid)
                
                # Add embeddings in batch
                embeddings_array = np.array(embeddings, dtype=np.float32)
                self.faiss_index.add_embeddings_batch(embeddings_array, product_ids)
                
                # Store metadata
                self.product_store.add_products_batch(metadatas)
                
                # Save index
                self.faiss_index.save()
                
                logger.info(f"✓ Indexed {len(embeddings)} products successfully")
        
        except Exception as e:
            logger.error(f"Batch indexing failed: {str(e)}")
            raise
    
    def remove_product(self, product_id: str) -> bool:
        """
        Remove product from index
        
        Args:
            product_id: Product identifier
            
        Returns:
            True if removed, False if not found
        """
        if not self.is_initialized:
            self.initialize()
        
        try:
            removed_from_index = self.faiss_index.remove_product(product_id)
            removed_from_store = self.product_store.remove_product(product_id)
            
            if removed_from_index or removed_from_store:
                self.faiss_index.save()
                logger.info(f"✓ Removed product: {product_id}")
                return True
            
            return False
        
        except Exception as e:
            logger.error(f"Failed to remove product {product_id}: {str(e)}")
            raise
    
    def rebuild_index(self, clear_existing: bool = True) -> None:
        """
        Rebuild the entire index from scratch
        
        Args:
            clear_existing: Whether to clear existing index
        """
        if not self.is_initialized:
            self.initialize()
        
        try:
            logger.info("Rebuilding index...")
            
            if clear_existing:
                self.faiss_index.clear()
                logger.info("Cleared existing index")
            
            # Get all products
            all_products = self.product_store.get_all_products()
            
            if not all_products:
                logger.info("No products to index")
                return
            
            # Collect products for batch processing
            products_to_index = []
            
            for product_id, product_data in all_products.items():
                # Use image_path if available, otherwise image_url
                image_data = product_data.get("image_path") or product_data.get("image_url")
                
                if image_data:
                    products_to_index.append({
                        "product_id": product_id,
                        "image_data": image_data,
                        "metadata": ProductMetadata(**product_data)
                    })
            
            # Index in batch
            if products_to_index:
                self.index_products_batch(products_to_index)
                logger.info(f"✓ Rebuilt index with {len(products_to_index)} products")
        
        except Exception as e:
            logger.error(f"Failed to rebuild index: {str(e)}")
            raise
    
    def get_stats(self) -> Dict:
        """Get service statistics"""
        if not self.is_initialized:
            self.initialize()
        
        return {
            "service_status": "initialized",
            "clip_model": CLIP_MODEL_NAME,
            "device": DEVICE,
            "indexed_products": self.faiss_index.indexed_count,
            "embedding_dimension": self.faiss_index.embedding_dim,
            "total_products_in_store": self.product_store.count()
        }


# Global service instance
_service_instance = None


def get_visual_search_service() -> VisualSearchService:
    """
    Get or create global service instance
    """
    global _service_instance
    if _service_instance is None:
        _service_instance = VisualSearchService()
        _service_instance.initialize()
    return _service_instance
