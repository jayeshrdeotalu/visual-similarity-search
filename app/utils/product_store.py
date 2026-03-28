"""
Product metadata storage and management
"""
import json
from pathlib import Path
from typing import Dict, Optional, List
from app.models.schemas import ProductMetadata


class ProductStore:
    """
    Simple JSON-based product metadata storage
    (Can be replaced with database in production)
    """
    
    def __init__(self, storage_path: str):
        """
        Initialize product store
        
        Args:
            storage_path: Path to JSON file storing products
        """
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.products: Dict[str, dict] = {}
        
        # Load existing products
        if self.storage_path.exists():
            self._load()
    
    def _load(self) -> None:
        """Load products from disk"""
        try:
            with open(self.storage_path, "r") as f:
                self.products = json.load(f)
            print(f"✓ Loaded {len(self.products)} products from {self.storage_path}")
        except Exception as e:
            print(f"⚠ Failed to load products: {str(e)}")
            self.products = {}
    
    def _save(self) -> None:
        """Save products to disk"""
        try:
            with open(self.storage_path, "w") as f:
                json.dump(self.products, f, indent=2)
        except Exception as e:
            print(f"⚠ Failed to save products: {str(e)}")
    
    def add_product(self, product: ProductMetadata) -> None:
        """
        Add or update a product
        
        Args:
            product: Product metadata
        """
        self.products[product.product_id] = product.model_dump(exclude_none=True)
        self._save()
    
    def add_products_batch(self, products: List[ProductMetadata]) -> None:
        """
        Add multiple products
        
        Args:
            products: List of product metadata
        """
        for product in products:
            self.products[product.product_id] = product.model_dump(exclude_none=True)
        self._save()
    
    def get_product(self, product_id: str) -> Optional[dict]:
        """
        Get product by ID
        
        Args:
            product_id: Product identifier
            
        Returns:
            Product metadata dict or None
        """
        return self.products.get(product_id)
    
    def get_products(self, product_ids: List[str]) -> List[dict]:
        """
        Get multiple products
        
        Args:
            product_ids: List of product IDs
            
        Returns:
            List of product metadata dicts
        """
        products = []
        for pid in product_ids:
            if pid in self.products:
                products.append(self.products[pid])
        return products
    
    def remove_product(self, product_id: str) -> bool:
        """
        Remove a product
        
        Args:
            product_id: Product identifier
            
        Returns:
            True if removed, False if not found
        """
        if product_id in self.products:
            del self.products[product_id]
            self._save()
            return True
        return False
    
    def exists(self, product_id: str) -> bool:
        """Check if product exists"""
        return product_id in self.products
    
    def get_all_products(self) -> Dict[str, dict]:
        """Get all products"""
        return self.products.copy()
    
    def count(self) -> int:
        """Get total number of products"""
        return len(self.products)
    
    def clear(self) -> None:
        """Clear all products"""
        self.products.clear()
        self._save()


# Global product store instance
_store_instance = None


def get_product_store(storage_path: str = None) -> ProductStore:
    """
    Get or create global product store instance
    """
    global _store_instance
    if _store_instance is None:
        from app.config import PRODUCTS_DIR
        if storage_path is None:
            storage_path = str(PRODUCTS_DIR / "products.json")
        _store_instance = ProductStore(storage_path)
    return _store_instance
