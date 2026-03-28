# Project Structure & File Documentation

Complete file manifest for the Visual Search Service.

---

## 📁 Directory Structure

```
visual-search/
│
├── 📄 README.md                 # Complete documentation
├── 📄 QUICKSTART.md             # 5-minute quick start
├── 📄 DEPLOYMENT.md             # Production deployment guide
├── 📄 requirements.txt           # Python dependencies
├── 📄 requirements-dev.txt       # Development dependencies
├── 📄 setup.sh                  # Automated setup script
├── 📄 .env.example              # Environment variables template
├── 📄 .gitignore                # Git ignore rules
├── 📄 Dockerfile                # Docker image definition
├── 📄 docker-compose.yml        # Docker Compose for dev
├── 📄 gunicorn_config.py        # Gunicorn production config
├── 📄 schema.sql                # PostgreSQL schema (optional)
│
├── 📁 app/                      # FastAPI Application
│   ├── 📄 main.py               # FastAPI app entry point
│   ├── 📄 config.py             # Configuration settings
│   │
│   ├── 📁 routes/               # API Endpoints
│   │   ├── __init__.py
│   │   ├── 📄 health.py         # Health checks & root
│   │   ├── 📄 search.py         # Image/text search endpoints
│   │   ├── 📄 products.py       # Product management endpoints
│   │   └── 📄 index.py          # Index management endpoints
│   │
│   ├── 📁 services/             # Business Logic Layer
│   │   ├── __init__.py
│   │   └── 📄 visual_search.py  # Core search service
│   │
│   ├── 📁 models/               # Data Models
│   │   ├── __init__.py
│   │   └── 📄 schemas.py        # Pydantic request/response schemas
│   │
│   └── 📁 utils/                # Utilities
│       ├── __init__.py
│       ├── 📄 image_processor.py # Image preprocessing (CLIP compatible)
│       └── 📄 product_store.py  # Product metadata storage
│
├── 📁 ml/                       # Machine Learning Components
│   ├── 📄 embedding.py          # CLIP model wrapper
│   └── 📄 index.py              # FAISS index management
│
├── 📁 scripts/                  # Helper Scripts
│   ├── 📄 build_index.py        # Build FAISS index from images
│   ├── 📄 download_samples.py   # Download sample product images
│   └── 📄 test_api.py           # API testing & examples
│
└── 📁 data/                     # Data Storage
    ├── 📁 images/               # Product images
    ├── 📁 products/             # Product metadata (JSON)
    ├── 📄 index.faiss           # FAISS index file
    └── 📄 product_mapping.json  # Index to product ID mapping
```

---

## 📋 File Documentation

### Root Level Files

| File | Purpose | Type |
|------|---------|------|
| `README.md` | Complete project documentation with all features | Markdown |
| `QUICKSTART.md` | Quick start guide (5 minutes to running) | Markdown |
| `DEPLOYMENT.md` | Production deployment guide | Markdown |
| `requirements.txt` | All Python dependencies with versions | Text |
| `requirements-dev.txt` | Development and testing dependencies | Text |
| `setup.sh` | Automated setup and installation script | Bash |
| `.env.example` | Template for environment variables | Text |
| `.gitignore` | Git ignore patterns | Text |
| `Dockerfile` | Multi-stage Docker image for production | Docker |
| `docker-compose.yml` | Docker Compose for local development | YAML |
| `gunicorn_config.py` | Gunicorn WSGI server configuration | Python |
| `schema.sql` | PostgreSQL schema for production (optional) | SQL |

### Application Files (`app/`)

#### `app/main.py`
- FastAPI application entry point
- Sets up CORS middleware
- Includes all route routers
- Startup/shutdown event handlers
- Global exception handling
- Logging configuration

#### `app/config.py`
- Centralized configuration settings
- CLIP model parameters (model name, device)
- FAISS index paths
- Search parameters (top_k, thresholds)
- Database configuration
- Batch processing settings
- Directory definitions

#### Routes (`app/routes/`)

**`health.py`**
- `GET /health` - Health check endpoint
- `GET /` - Root endpoint with API info

**`search.py`**
- `POST /api/v1/search-by-image` - Image-based similarity search
- `POST /api/v1/search-by-text` - Text-based hybrid search

**`products.py`**
- `POST /api/v1/products/add` - Add single product
- `POST /api/v1/products/remove` - Remove product
- `POST /api/v1/products/batch-add` - Batch add products

**`index.py`**
- `GET /api/v1/index/status` - Get index status
- `POST /api/v1/index/rebuild` - Rebuild entire index
- `POST /api/v1/index/clear` - Clear index (destructive)
- `GET /api/v1/index/stats` - Get detailed statistics

#### Services (`app/services/`)

**`visual_search.py`**
- `VisualSearchService` - Main service class
  - `initialize()` - Initialize all components
  - `search_by_image()` - Search for similar products
  - `index_product_image()` - Index single product
  - `index_products_batch()` - Batch indexing
  - `remove_product()` - Remove product from index
  - `rebuild_index()` - Rebuild entire index
  - `get_stats()` - Service statistics
- `get_visual_search_service()` - Singleton factory

#### Models (`app/models/`)

**`schemas.py`** - Pydantic data models
- `ProductSearchResult` - Single search result
- `SearchResponse` - Search response format
- `ProductMetadata` - Product information
- `AddProductRequest` - Add product request
- `RemoveProductRequest` - Remove product request
- `IndexStatusResponse` - Index status format
- `HealthResponse` - Health check response

#### Utils (`app/utils/`)

**`image_processor.py`**
- `ImageProcessor` - Image preprocessing
  - `load_image()` - Load from file path
  - `load_image_from_bytes()` - Load from bytes
  - `preprocess()` - Preprocess for CLIP
  - `preprocess_batch()` - Batch preprocessing
  - `resize_image()` - Resize with aspect ratio
- `get_image_processor()` - Singleton factory

**`product_store.py`**
- `ProductStore` - Product metadata storage
  - `add_product()` - Add/update product
  - `add_products_batch()` - Add multiple products
  - `get_product()` - Fetch product
  - `get_products()` - Fetch multiple products
  - `remove_product()` - Delete product
  - `get_all_products()` - Get all products
  - `count()` - Product count
- `get_product_store()` - Singleton factory

### Machine Learning (`ml/`)

**`embedding.py`**
- `CLIPEmbedder` - CLIP model wrapper
  - `load()` - Load model from huggingface
  - `encode_image()` - Generate image embedding
  - `encode_images_batch()` - Batch image encoding
  - `encode_text()` - Generate text embedding
  - `get_embedding_dim()` - Get embedding dimension
- `get_clip_model()` - Singleton factory

**`index.py`**
- `FAISSIndex` - FAISS index management
  - `create()` - Create new index
  - `load()` - Load from disk
  - `save()` - Save to disk
  - `add_embedding()` - Add single embedding
  - `add_embeddings_batch()` - Add multiple embeddings
  - `search()` - Similarity search
  - `remove_product()` - Remove product
  - `clear()` - Clear entire index
  - `get_stats()` - Index statistics
- `get_faiss_index()` - Singleton factory

### Scripts (`scripts/`)

**`build_index.py`**
- Command-line script to build FAISS index
- Loads images from directory
- Generates CLIP embeddings
- Creates and saves FAISS index
- Supports metadata JSON file
- Batch processing with progress bar
- CLI arguments: `--image-dir`, `--metadata-file`, `--clear`, `--batch-size`

**`download_samples.py`**
- Downloads 8 sample product images
- Creates product metadata JSON
- Uses Unsplash for free stock photos
- Generates `products_metadata.json`
- Stores images in `data/images/`

**`test_api.py`**
- API testing and integration examples
- Test functions for all endpoints
- HTTP requests using requests library
- CLI interface for specific tests
- Usage: `python test_api.py [command] [args]`

---

## 🔄 Component Interactions

```
HTTP Request
    ↓
FastAPI Router (routes/*.py)
    ↓
Service Layer (services/visual_search.py)
    ↓
    ├─→ Image Processor (utils/image_processor.py)
    ├─→ CLIP Model (ml/embedding.py)
    ├─→ FAISS Index (ml/index.py)
    └─→ Product Store (utils/product_store.py)
    ↓
Database/Storage
    ↓
JSON Response
```

---

## 🚀 Data Flow Examples

### Image Search Request

```
POST /api/v1/search-by-image
    ↓
routes/search.py:search_by_image()
    ↓
services/visual_search.py:search_by_image()
    ↓
ImageProcessor.preprocess(image)
    ↓
CLIPEmbedder.encode_image()
    ↓
FAISSIndex.search(embedding)
    ↓
ProductStore.get_products(product_ids)
    ↓
SearchResponse with results
```

### Add Product Request

```
POST /api/v1/products/add
    ↓
routes/products.py:add_product()
    ↓
services/visual_search.py:index_product_image()
    ↓
ImageProcessor.preprocess(image)
    ↓
CLIPEmbedder.encode_image()
    ↓
FAISSIndex.add_embedding()
FAISSIndex.save()
    ↓
ProductStore.add_product()
    ↓
Success response
```

---

## 💾 Configuration File

### `app/config.py` Settings

```python
# Model
CLIP_MODEL_NAME = "ViT-B/32"
DEVICE = "cpu"  # or "cuda"

# Search
DEFAULT_TOP_K = 10
MAX_TOP_K = 50

# Paths
FAISS_INDEX_PATH = "data/index.faiss"
PRODUCT_MAPPING_PATH = "data/product_mapping.json"

# Processing
BATCH_SIZE = 32
NUM_WORKERS = 4
IMAGE_SIZE = 224

# API
API_PREFIX = "/api/v1"
CORS_ORIGINS = ["*"]
```

---

## 📦 Dependencies

### Core ML/AI
- `torch` - Deep learning framework
- `torchvision` - Computer vision utilities
- `open-clip-torch` - CLIP model implementation
- `faiss-cpu` - Vector similarity search

### Web Framework
- `fastapi` - Modern Python web framework
- `uvicorn` - ASGI server
- `pydantic` - Data validation

### Image Processing
- `Pillow` - Image manipulation
- `numpy` - Numerical computing

### Database (Optional)
- `sqlalchemy` - ORM
- `psycopg2` - PostgreSQL adapter

### Utilities
- `requests` - HTTP client
- `tqdm` - Progress bars
- `python-dotenv` - Environment variables

---

## 🔌 Extension Points

### Add Custom Search Algorithm

1. Create `ml/custom_search.py`
2. Implement search interface
3. Update `services/visual_search.py`
4. Add new endpoint in `routes/search.py`

### Add Database Support

1. Create `app/db/models.py` with SQLAlchemy models
2. Create `app/db/database.py` for connection
3. Replace ProductStore with database queries
4. Run migrations with Alembic

### Add Authentication

1. Create middleware in `app/middleware/auth.py`
2. Add key validation
3. Include in `app/main.py`
4. Update endpoints to require auth

---

## 📊 File Size Summary

Typical project footprint:
- Source code: ~50 KB
- FAISS index (10K products): ~50-100 MB
- Product metadata: ~5-10 MB
- Docker image: ~3-4 GB
- Total with sample data: ~500 MB

---

## 🔄 Development Workflow

1. **Edit code** → Source code files in `app/`
2. **Test locally** → Run `scripts/test_api.py`
3. **Build/deploy** → Use Docker or `setup.sh`
4. **Monitor** → Check logs and `/health`

---

## 📚 Documentation Files

| Document | Content |
|----------|---------|
| `README.md` | Complete feature documentation |
| `QUICKSTART.md` | Fast setup guide |
| `DEPLOYMENT.md` | Production deployment guide |
| `MANIFEST.md` | This file - project structure |

---

Last Updated: March 2024
