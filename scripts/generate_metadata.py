import json

MAPPING_FILE = "data/index_mapping.json"
OUTPUT_FILE = "data/products_metadata.json"

def generate_metadata():
    with open(MAPPING_FILE, "r") as f:
        data = json.load(f)

    product_mapping = data.get("product_mapping", {})

    metadata = {}

    for idx, product_id in product_mapping.items():

        # Safety check
        if not isinstance(product_id, str):
            print(f"Skipping invalid entry: {product_id}")
            continue

        # Extract category
        category = product_id.split("-")[0]

        metadata[product_id] = {
            "product_id": product_id,
            "name": product_id.replace("-", " ").title(),
            "category": category,
            "price": 25,
            "image_path": f"data/images/{product_id}.jpg"
        }

    with open(OUTPUT_FILE, "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"Generated metadata for {len(metadata)} products")


if __name__ == "__main__":
    generate_metadata()