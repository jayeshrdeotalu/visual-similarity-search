"""
Download sample product images for testing
"""
import os
import json
import logging
import requests
from pathlib import Path
from tqdm import tqdm

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Sample products with image URLs (using free stock photos)
SAMPLE_PRODUCTS = [
    {
        "product_id": "red_sneakers_1",
        "name": "Red Running Sneakers",
        "description": "High-quality athletic running shoes",
        "price": 79.99,
        "category": "Footwear",
        "tags": ["red", "sneakers", "athletic", "shoes"],
        "image_url": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=500&h=500&fit=crop"
    },
    {
        "product_id": "blue_jacket_1",
        "name": "Blue Winter Jacket",
        "description": "Warm and comfortable winter jacket",
        "price": 129.99,
        "category": "Clothing",
        "tags": ["blue", "jacket", "winter", "outerwear"],
        "image_url": "https://images.unsplash.com/photo-1551028719-00167b16ebc5?w=500&h=500&fit=crop"
    },
    {
        "product_id": "white_tshirt_1",
        "name": "Classic White T-Shirt",
        "description": "Comfortable cotton t-shirt",
        "price": 29.99,
        "category": "Clothing",
        "tags": ["white", "tshirt", "casual", "cotton"],
        "image_url": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=500&h=500&fit=crop"
    },
    {
        "product_id": "black_backpack_1",
        "name": "Black Utility Backpack",
        "description": "Durable backpack for travel and daily use",
        "price": 59.99,
        "category": "Accessories",
        "tags": ["black", "backpack", "travel", "bag"],
        "image_url": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=500&h=500&fit=crop"
    },
    {
        "product_id": "gray_sneakers_1",
        "name": "Gray Casual Sneakers",
        "description": "Stylish and comfortable everyday sneakers",
        "price": 69.99,
        "category": "Footwear",
        "tags": ["gray", "sneakers", "casual", "shoes"],
        "image_url": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=500&h=500&fit=crop&q=80&crop=entropy&cs=tinysrgb"
    },
    {
        "product_id": "green_hoodie_1",
        "name": "Green Pullover Hoodie",
        "description": "Cozy pullover hoodie for casual wear",
        "price": 49.99,
        "category": "Clothing",
        "tags": ["green", "hoodie", "casual", "sweatshirt"],
        "image_url": "https://images.unsplash.com/photo-1556821840-44dfe0b13ff0?w=500&h=500&fit=crop"
    },
    {
        "product_id": "brown_boots_1",
        "name": "Brown Leather Boots",
        "description": "Premium leather boots for style and comfort",
        "price": 149.99,
        "category": "Footwear",
        "tags": ["brown", "boots", "leather", "shoes"],
        "image_url": "https://images.unsplash.com/photo-1543163521-1bf539c55dd2?w=500&h=500&fit=crop"
    },
    {
        "product_id": "navy_cap_1",
        "name": "Navy Baseball Cap",
        "description": "Classic baseball cap for sun protection",
        "price": 19.99,
        "category": "Accessories",
        "tags": ["navy", "cap", "baseball", "hat"],
        "image_url": "https://images.unsplash.com/photo-1594623930572-300126f5f3ee?w=500&h=500&fit=crop"
    },
]


def download_images(output_dir: str = "./data/images"):
    """
    Download sample product images
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Downloading sample images to {output_dir}...")
    
    metadata = {}
    
    for product in tqdm(SAMPLE_PRODUCTS, desc="Downloading images"):
        product_id = product["product_id"]
        image_url = product["image_url"]
        
        # Download image
        try:
            response = requests.get(image_url, timeout=10)
            response.raise_for_status()
            
            # Save image
            image_path = output_dir / f"{product_id}.jpg"
            with open(image_path, "wb") as f:
                f.write(response.content)
            
            # Store metadata (without image_url)
            product_data = {k: v for k, v in product.items() if k != "image_url"}
            product_data["image_path"] = str(image_path)
            metadata[product_id] = product_data
            
            logger.info(f"✓ Downloaded {product_id}")
        
        except Exception as e:
            logger.warning(f"✗ Failed to download {product_id}: {str(e)}")
            continue
    
    # Save metadata
    metadata_file = output_dir.parent / "products_metadata.json"
    with open(metadata_file, "w") as f:
        json.dump(metadata, f, indent=2)
    
    logger.info(f"✓ Downloaded {len(metadata)} product images")
    logger.info(f"✓ Metadata saved to {metadata_file}")
    
    return metadata_file


if __name__ == "__main__":
    import sys
    
    output_dir = sys.argv[1] if len(sys.argv) > 1 else "./data/images"
    download_images(output_dir)
