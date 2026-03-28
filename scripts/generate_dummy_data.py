import os
import requests
from pathlib import Path
import uuid
import json

OUTPUT_DIR = "data/images"
METADATA_FILE = "data/products_metadata.json"

CATEGORIES = {
    "shoes": ["running shoes", "sneakers"],
    "tshirts": ["t-shirt"],
    "jackets": ["jacket"],
    "bags": ["backpack"],
    "watches": ["watch"],
    "phones": ["smartphone"],
    "laptops": ["laptop"],
    "furniture": ["chair"],
    "food": ["pizza"],
    "bottles": ["water bottle"]
}

def download_image(query, save_path):
    url = f"https://source.unsplash.com/400x400/?{query}"
    img_data = requests.get(url).content
    
    with open(save_path, "wb") as f:
        f.write(img_data)

def main():
    Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)

    metadata = []

    for category, queries in CATEGORIES.items():
        for i in range(10):  # 10 images per category
            query = queries[i % len(queries)]
            product_id = f"{category}_{uuid.uuid4().hex[:8]}"
            filename = f"{product_id}.jpg"
            path = os.path.join(OUTPUT_DIR, filename)

            print(f"Downloading {query}...")
            download_image(query, path)

            metadata.append({
                "product_id": product_id,
                "name": f"{category}_{i}",
                "category": category,
                "price": round(10 + i * 5, 2),
                "image_path": path
            })

    with open(METADATA_FILE, "w") as f:
        json.dump(metadata, f, indent=2)

    print("✅ Dummy dataset created!")

if __name__ == "__main__":
    main()