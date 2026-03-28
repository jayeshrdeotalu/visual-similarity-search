#!/bin/bash
# Setup script - Install and configure visual search service

set -e

echo "======================================"
echo "Visual Search Service - Setup Script"
echo "======================================"

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check Python version
echo -e "${BLUE}Checking Python version...${NC}"
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python $python_version installed"

# Create virtual environment
echo -e "${BLUE}Creating virtual environment...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo -e "${BLUE}Activating virtual environment...${NC}"
source venv/bin/activate ||true
echo "✓ Virtual environment activated"

# Install dependencies
echo -e "${BLUE}Installing dependencies...${NC}"
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
echo "✓ Dependencies installed"

# Create necessary directories
echo -e "${BLUE}Creating directories...${NC}"
mkdir -p data/images data/products
echo "✓ Directories created"

# Download sample data
echo -e "${BLUE}Downloading sample product images...${NC}"
python scripts/download_samples.py
echo "✓ Sample images downloaded"

# Build index
echo -e "${BLUE}Building FAISS index...${NC}"
python scripts/build_index.py \
    --image-dir ./data/images \
    --metadata-file ./data/products_metadata.json
echo "✓ Index built successfully"

# Print summary
echo ""
echo "======================================"
echo -e "${GREEN}Setup Complete!${NC}"
echo "======================================"
echo ""
echo "Next steps:"
echo ""
echo "1. Start the server:"
echo "   python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
echo ""
echo "2. Open in browser:"
echo "   http://localhost:8000/docs"
echo ""
echo "3. Run tests:"
echo "   python scripts/test_api.py"
echo ""
echo "======================================"
