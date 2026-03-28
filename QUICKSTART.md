# Quick Start Guide

Get the Visual Search Service running in 5 minutes.

## 1. Install Dependencies

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

**Time: ~3-5 minutes** (first time downloads CLIP model)

## 2. Download Sample Data

```bash
python scripts/download_samples.py
```

**Time: ~1-2 minutes** (downloads 8 sample product images)

## 3. Build Search Index

```bash
python scripts/build_index.py
```

**Time: ~2-3 minutes** (creates FAISS index with embeddings)

## 4. Start Server

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**Output should show:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

## 5. Test Search

Open in browser: **http://localhost:8000/docs**

Or use curl:

```bash
# Test health
curl http://localhost:8000/health

# Test search
curl -X POST http://localhost:8000/api/v1/search-by-image \
  -F "file=@data/images/red_sneakers_1.jpg" \
  -F "top_k=5"
```

---

## What's Running?

✅ **CLIP Model** - Generates visual embeddings (ViT-B/32)  
✅ **FAISS Index** - Stores 8 sample products (~150K embeddings)  
✅ **FastAPI Server** - REST API on port 8000  
✅ **Product Metadata** - JSON storage for product info  

---

## Next Steps

### 1. Add Your Own Products

```bash
curl -X POST http://localhost:8000/api/v1/products/add \
  -F "file=@your-image.jpg" \
  -F "product_id=your_product_123" \
  -F "name=Your Product Name" \
  -F "price=99.99"
```

### 2. Search with Your Images

```bash
curl -X POST http://localhost:8000/api/v1/search-by-image \
  -F "file=@search-image.jpg" \
  -F "top_k=10"
```

### 3. Check Index Status

```bash
curl http://localhost:8000/api/v1/index/status
```

---

## Configuration

Edit `app/config.py` to customize:

```python
CLIP_MODEL_NAME = "ViT-B/32"      # Change model size
DEVICE = "cuda"                    # Use GPU if available
DEFAULT_TOP_K = 10                 # Default results
```

---

## Troubleshooting

**OUT OF MEMORY:**
- Reduce batch size in config
- Use CPU mode (disable CUDA)
- Use smaller model (ViT-B/16 instead of ViT-L/14)

**SLOW PERFORMANCE:**
- Enable GPU with `DEVICE = "cuda"`
- Check if CUDA is available: `python -c "import torch; print(torch.cuda.is_available())"`

**INDEX NOT FOUND:**
- Run: `python scripts/build_index.py`

---

## API Documentation

Visit: **http://localhost:8000/docs**

Interactive API documentation with try-it-out feature.

---

## Project Structure

```
visual-search/
├── app/               # FastAPI application
├── ml/                # ML models (CLIP, FAISS)
├── scripts/           # Helper scripts
├── data/              # Products & embeddings
└── README.md          # Full documentation
```

---

## Key Files

| File | Purpose |
|------|---------|
| `app/main.py` | FastAPI app entry point |
| `app/services/visual_search.py` | Core search logic |
| `ml/embedding.py` | CLIP model wrapper |
| `ml/index.py` | FAISS index management |
| `scripts/build_index.py` | Batch indexing script |

---

## Common Commands

```bash
# Start server (development)
python -m uvicorn app.main:app --reload

# Start server (production)
gunicorn app.main:app --config gunicorn_config.py

# Build index
python scripts/build_index.py

# Download samples
python scripts/download_samples.py

# Run tests
python scripts/test_api.py

# Docker
docker build -t visual-search .
docker run -p 8000:8000 visual-search
```

---

## Production Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for:
- Docker & Docker Compose
- Cloud platforms (AWS, GCP, Azure)
- Kubernetes
- Linux servers
- Scaling & monitoring

---

## Full Documentation

For detailed information, see [README.md](README.md)

---

**You're ready to search!** 🚀
