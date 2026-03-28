"""
API test script - Examples of how to use the visual search API
"""
import requests
import json
from pathlib import Path


BASE_URL = "http://localhost:8000"
API_PREFIX = "/api/v1"


def test_health():
    """Test health endpoint"""
    print("\n" + "="*60)
    print("Testing: GET /health")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")


def test_search_by_image(image_path: str):
    """Test image search"""
    print("\n" + "="*60)
    print(f"Testing: POST /search-by-image")
    print("="*60)
    
    if not Path(image_path).exists():
        print(f"Image not found: {image_path}")
        return
    
    with open(image_path, "rb") as f:
        files = {"file": f}
        params = {"top_k": 5}
        response = requests.post(
            f"{BASE_URL}{API_PREFIX}/search-by-image",
            files=files,
            params=params
        )
    
    print(f"Status: {response.status_code}")
    result = response.json()
    
    if result.get("success"):
        print(f"Query time: {result['query_time_ms']:.2f}ms")
        print(f"Results found: {result['results_count']}")
        
        for i, product in enumerate(result["results"], 1):
            print(f"\n  {i}. {product['name']}")
            print(f"     Product ID: {product['product_id']}")
            print(f"     Similarity Score: {product['similarity_score']:.4f}")
            if product.get("price"):
                print(f"     Price: ${product['price']}")
    else:
        print("Search failed!")
    
    print(json.dumps(result, indent=2))


def test_add_product(image_path: str, product_id: str, name: str):
    """Test adding a product"""
    print("\n" + "="*60)
    print(f"Testing: POST /products/add")
    print("="*60)
    
    if not Path(image_path).exists():
        print(f"Image not found: {image_path}")
        return
    
    with open(image_path, "rb") as f:
        files = {"file": f}
        params = {
            "product_id": product_id,
            "name": name,
            "price": 99.99,
            "category": "Test"
        }
        response = requests.post(
            f"{BASE_URL}{API_PREFIX}/products/add",
            files=files,
            params=params
        )
    
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")


def test_index_status():
    """Test index status"""
    print("\n" + "="*60)
    print("Testing: GET /index/status")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}{API_PREFIX}/index/status")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")


def test_index_stats():
    """Test index stats"""
    print("\n" + "="*60)
    print("Testing: GET /index/stats")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}{API_PREFIX}/index/stats")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")


def test_search_by_text(query: str):
    """Test text search"""
    print("\n" + "="*60)
    print(f"Testing: POST /search-by-text")
    print("="*60)
    
    params = {
        "query": query,
        "top_k": 5
    }
    response = requests.get(
        f"{BASE_URL}{API_PREFIX}/search-by-text",
        params=params
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")


def run_all_tests():
    """Run all tests"""
    print("\n" + "="*80)
    print("VISUAL SEARCH API - TEST SUITE")
    print("="*80)
    
    # Test health
    test_health()
    
    # Test index status
    test_index_status()
    
    # Test stats
    test_index_stats()
    
    # Find a sample image to test with
    sample_image = Path("./data/images/red_sneakers_1.jpg")
    if sample_image.exists():
        test_search_by_image(str(sample_image))
    else:
        print(f"\nNote: Sample image not found at {sample_image}")
        print("Run: python scripts/download_samples.py")
    
    print("\n" + "="*80)
    print("TEST SUITE COMPLETE")
    print("="*80)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "search" and len(sys.argv) > 2:
            test_search_by_image(sys.argv[2])
        elif sys.argv[1] == "add" and len(sys.argv) > 4:
            test_add_product(sys.argv[2], sys.argv[3], sys.argv[4])
        elif sys.argv[1] == "text" and len(sys.argv) > 2:
            test_search_by_text(" ".join(sys.argv[2:]))
        else:
            print("Usage:")
            print("  python test_api.py                          # Run all tests")
            print("  python test_api.py search <image_path>      # Test image search")
            print("  python test_api.py add <path> <id> <name>   # Test add product")
            print("  python test_api.py text <query>             # Test text search")
    else:
        run_all_tests()
