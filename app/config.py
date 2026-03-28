"""
Configuration settings for the visual search service
"""
import os
from pathlib import Path

# Application Settings
APP_NAME = "Visual Search Service"
APP_VERSION = "1.0.0"
DEBUG = os.getenv("DEBUG", "False") == "True"

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
IMAGES_DIR = DATA_DIR / "images"
PRODUCTS_DIR = DATA_DIR / "products"
MODELS_DIR = BASE_DIR / "models"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
IMAGES_DIR.mkdir(exist_ok=True)
PRODUCTS_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)

# FAISS Configuration
FAISS_INDEX_PATH = str(DATA_DIR / "index.faiss")
PRODUCT_MAPPING_PATH = str(DATA_DIR / "product_mapping.json")

# CLIP Model Configuration
CLIP_MODEL_NAME = "ViT-B/32"  # Options: ViT-B/32, ViT-B/16, ViT-L/14, etc.
DEVICE = "cuda" if os.getenv("USE_CUDA", "False") == "True" else "cpu"

# Search Configuration
DEFAULT_TOP_K = 10
MAX_TOP_K = 50
SIMILARITY_THRESHOLD = 0.0  # Return all results, filter by score if needed

# Image Processing
IMAGE_SIZE = 224
IMAGE_FORMATS = {"png", "jpg", "jpeg", "webp"}
MAX_IMAGE_SIZE_MB = 10

# API Configuration
API_PREFIX = "/api/v1"
CORS_ORIGINS = ["*"]

# Database Configuration (Optional - if using PostgreSQL)
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://user:password@localhost:5432/visual_search"
)

# Batch Processing
BATCH_SIZE = 32
NUM_WORKERS = 4

# Cache Configuration
ENABLE_CACHE = True
CACHE_TTL_SECONDS = 3600

# Embedding Cache
EMBEDDING_CACHE_ENABLED = True
EMBEDDING_CACHE_DIR = DATA_DIR / "embedding_cache"
EMBEDDING_CACHE_DIR.mkdir(exist_ok=True)
