# Visual Search Service - Production-Ready Backend

A complete, scalable visual search system for e-commerce using CLIP embeddings and FAISS similarity search. Find visually similar products instantly.

## 🎯 Features

- **CLIP-based Visual Search**: Generate embeddings using OpenAI's CLIP model
- **Fast Similarity Search**: FAISS-powered vector search with cosine similarity
- **REST API**: FastAPI-based production-ready endpoints
- **Batch Processing**: Index multiple products efficiently
- **Modular Design**: Separated concerns (ML, API, storage)
- **Hybrid Search**: Search by image or text
- **Product Management**: Add/remove/update products dynamically
- **Index Management**: Rebuild, clear, and manage indexes
- **Comprehensive Logging**: Full observability and debugging

---

## 📋 Architecture

```
visual-search/
│
├── app/                           # FastAPI application
│   ├── main.py                    # Application entry point
│   ├── config.py                  # Configuration settings
│   ├── routes/                    # API endpoints
│   │   ├── health.py              # Health checks
│   │   ├── search.py              # Search endpoints
│   │   ├── products.py            # Product management
│   │   └── index.py               # Index management
│   ├── services/                  # Business logic
│   │   └── visual_search.py       # Main search service
│   ├── models/                    # Data models
│   │   └── schemas.py             # Pydantic schemas
│   └── utils/                     # Utilities
│       ├── image_processor.py     # Image preprocessing
│       └── product_store.py       # Metadata storage
│
├── ml/                            # ML components
│   ├── embedding.py               # CLIP embedding generation
│   └── index.py                   # FAISS index management
│
├── scripts/                       # Helper scripts
│   ├── build_index.py             # Build index from images
│   ├── download_samples.py        # Download sample images
│   └── test_api.py                # API testing
│
├── data/                          # Data storage
│   ├── images/                    # Product images
│   ├── products/                  # Product metadata
│   ├── index.faiss                # FAISS index
│   └── product_mapping.json       # Index mapping
│
├── requirements.txt               # Python dependencies
├── README.md                      # Documentation
└── .env                          # Environment variables (optional)
```

---

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.9+
- 8GB RAM minimum (for CLIP model)
- GPU optional (CUDA 11.8+ supported)

### 2. Installation

```bash
# Clone/download the project
cd visual-search

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies (CPU)
pip install -r requirements.txt

# Install dependencies (GPU - CUDA)
# pip install torch torchvision torch-cuda-11.8 -f https://download.pytorch.org/whl/torch_stable.html
# pip install -r requirements.txt
```

### 3. Download Sample Data

```bash
python scripts/download_samples.py
```

This downloads 8 sample products with metadata.

### 4. Build Index

```bash
python scripts/build_index.py \
  --image-dir ./data/images \
  --metadata-file ./data/products_metadata.json
```

### 5. Start Server

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Server starts at: http://localhost:8000

---

## 📡 API Endpoints

### Health & Status

#### `GET /health`
Health check with service status
```bash
curl http://localhost:8000/health
```

#### `GET /api/v1/index/status`
Current index statistics
```bash
curl http://localhost:8000/api/v1/index/status
```

---

### Search Endpoints

#### `POST /api/v1/search-by-image`
Search for products by uploaded image
```bash
curl -X POST http://localhost:8000/api/v1/search-by-image \
  -F "file=@product.jpg" \
  -H "Content-Type: multipart/form-data"
```

**Query Parameters:**
- `top_k` (int, 1-50): Number of results (default: 10)

**Response:**
```json
{
  "success": true,
  "query_time_ms": 125.5,
  "results_count": 5,
  "results": [
    {
      "product_id": "red_sneakers_1",
      "name": "Red Running Sneakers",
      "similarity_score": 0.92,
      "price": 79.99,
      "image_url": "/images/red_sneakers_1.jpg"
    }
  ]
}
```

#### `POST /api/v1/search-by-text` (Hybrid Search)
Search using text description
```bash
curl -X POST "http://localhost:8000/api/v1/search-by-text?query=red%20shoes&top_k=5"
```

---

### Product Management

#### `POST /api/v1/products/add`
Add a product to the index
```bash
curl -X POST http://localhost:8000/api/v1/products/add \
  -F "file=@shoe.jpg" \
  -F "product_id=new_shoe_123" \
  -F "name=New Shoe" \
  -F "price=89.99" \
  -F "category=Footwear"
```

#### `POST /api/v1/products/remove`
Remove a product from index
```bash
curl -X POST http://localhost:8000/api/v1/products/remove \
  -H "Content-Type: application/json" \
  -d '{"product_id": "product_123"}'
```

#### `POST /api/v1/products/batch-add`
Add multiple products at once
```bash
curl -X POST http://localhost:8000/api/v1/products/batch-add \
  -F "files=@shoe1.jpg" \
  -F "files=@shoe2.jpg" \
  -F "files=@shirt.jpg"
```

---

### Index Management

#### `GET /api/v1/index/stats`
Get detailed index statistics
```bash
curl http://localhost:8000/api/v1/index/stats
```

#### `POST /api/v1/index/rebuild`
Rebuild entire index
```bash
curl -X POST http://localhost:8000/api/v1/index/rebuild
```

#### `POST /api/v1/index/clear`
Clear all indexed data (WARNING: Destructive)
```bash
curl -X POST http://localhost:8000/api/v1/index/clear
```

---

## 🧪 Testing

### Run Test Suite
```bash
python scripts/test_api.py
```

### Test Specific Endpoint
```bash
# Test image search
python scripts/test_api.py search ./data/images/red_sneakers_1.jpg

# Test text search
python scripts/test_api.py text "red shoes"

# Test add product
python scripts/test_api.py add ./shoe.jpg my_shoe_123 "My Shoe"
```

---

## ⚙️ Configuration

Edit `app/config.py` to customize:

### Model & Device
```python
CLIP_MODEL_NAME = "ViT-B/32"  # or ViT-B/16, ViT-L/14, etc.
DEVICE = "cuda"  # or "cpu"
```

### Search Parameters
```python
DEFAULT_TOP_K = 10          # Default number of results
MAX_TOP_K = 50              # Maximum results per query
SIMILARITY_THRESHOLD = 0.0  # Minimum similarity score
```

### Batch Processing
```python
BATCH_SIZE = 32             # Batch processing size
NUM_WORKERS = 4             # Number of workers
```

---

## 🔧 Development

### Add Custom Endpoint

1. Create new routes file in `app/routes/`
2. Include router in `app/main.py`

Example:
```python
# app/routes/custom.py
from fastapi import APIRouter
router = APIRouter(prefix="/api/v1", tags=["custom"])

@router.get("/custom-endpoint")
async def custom():
    return {"message": "Custom endpoint"}
```

### Extend Service

Modify `app/services/visual_search.py` to add custom logic.

---

## 📦 Production Deployment

### Docker Support

Create `Dockerfile`:
```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t visual-search .
docker run -p 8000:8000 visual-search
```

### Gunicorn (Production Server)

```bash
pip install gunicorn

gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

### Environment Variables

Create `.env`:
```
DEBUG=False
DATABASE_URL=postgresql://user:pass@localhost/db
CLIP_MODEL_NAME=ViT-B/32
USE_CUDA=True
```

---

## 🚀 Performance Optimization

### Tips for Large Datasets

1. **Batch Indexing**: Use batch operations for multiple products
2. **Image Preprocessing**: Resize images before upload
3. **GPU Usage**: Enable CUDA for 10-20x speedup
4. **Caching**: Enable embedding cache in config
5. **Index Serialization**: Save index regularly

### Benchmarks (Sample Data)
- Image search: ~50-150ms (CPU), ~10-30ms (GPU)
- Indexing: ~100-200ms per product (CPU)
- Memory: ~500MB for 10K products

---

## 🐛 Troubleshooting

### CLIP Model Download Fails
```bash
# Manual model download
python -c "import open_clip; open_clip.create_model_and_transforms('ViT-B-32', pretrained='openai')"
```

### FAISS Index Errors
```bash
# Rebuild index
python scripts/build_index.py --clear
```

### Out of Memory
- Reduce batch size in `app/config.py`
- Switch to CPU mode
- Use smaller CLIP model (ViT-B/32 instead of ViT-L/14)

### Slow Performance
- Check if using GPU: `nvidia-smi`
- Monitor logs for bottlenecks
- Increase `NUM_WORKERS` for batch processing

---

## 📚 API Documentation

Interactive API docs available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 🔐 Security Notes

⚠️ **For Production:**
- Set `DEBUG=False`
- Restrict CORS origins
- Add authentication middleware
- Validate file uploads
- Implement rate limiting
- Use HTTPS

Example security headers:
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://example.com"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

---

## 📊 Monitoring

### Logging

All operations are logged to console with timestamps:
```
2024-01-15 10:30:45 - visual_search - INFO - ✓ Indexed product: product_123
```

### Metrics

Check index status endpoint for metrics:
```json
{
  "indexed_products": 150,
  "embedding_dimension": 512,
  "index_type": "IndexFlatIP"
}
```

---

## 🤝 Integration Examples

### Python Client
```python
import requests

API_URL = "http://localhost:8000/api/v1"

# Search by image
with open("product.jpg", "rb") as f:
    response = requests.post(
        f"{API_URL}/search-by-image",
        files={"file": f},
        params={"top_k": 5}
    )
    results = response.json()["results"]
```

### JavaScript/React
```javascript
const formData = new FormData();
formData.append("file", imageFile);

const response = await fetch("http://localhost:8000/api/v1/search-by-image", {
  method: "POST",
  body: formData
});

const results = await response.json();
```

---

## 📈 Scaling Considerations

### For 100K+ Products

1. **Database**: Move from JSON to PostgreSQL
2. **Caching**: Add Redis for frequently searched products
3. **Load Balancing**: Run multiple services behind nginx
4. **Async Processing**: Use Celery for batch indexing
5. **Distributed Search**: Partition FAISS indexes across servers

---

## 🎓 Advanced Features

### Custom Embeddings

Replace CLIP with your own model:
```python
# ml/embedding.py
class CustomEmbedder:
    def encode_image(self, image):
        # Your custom logic
        return embeddings
```

### Metadata Enrichment

Add custom fields to products:
```python
# app/models/schemas.py
class ProductMetadata(BaseModel):
    # ... existing fields ...
    custom_field: Optional[str] = None
```

---

## 📝 License

MIT License - See LICENSE file

---

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create feature branch
3. Submit pull request

---

## 📧 Support

For issues and questions:
- Check troubleshooting section
- Review logs for error messages
- Check CLIP/FAISS documentation

---

## 🎉 Success Checklist

- [ ] Python 3.9+ installed
- [ ] Dependencies installed from requirements.txt
- [ ] Sample images downloaded
- [ ] Index built successfully
- [ ] Server running at http://localhost:8000
- [ ] Health check returning 200
- [ ] Test search working
- [ ] Index statistics showing products

**You're ready to deploy visual search to production!**

---

Last Updated: March 2024
