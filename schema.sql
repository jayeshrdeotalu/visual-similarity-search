"""
PostgreSQL schema for production product storage
(Optional - currently using JSON storage)
"""

# Create this in your database with:
# psql -U postgres -d visual_search -f schema.sql

CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    product_id VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    image_url VARCHAR(512),
    image_path VARCHAR(512),
    price DECIMAL(10, 2),
    category VARCHAR(100),
    tags TEXT[],
    indexed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    active BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS embeddings (
    id SERIAL PRIMARY KEY,
    product_id VARCHAR(100) UNIQUE NOT NULL REFERENCES products(product_id) ON DELETE CASCADE,
    faiss_index_position INTEGER NOT NULL,
    embedding_model VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS search_logs (
    id SERIAL PRIMARY KEY,
    query_type VARCHAR(50),  -- 'image' or 'text'
    results_count INTEGER,
    query_time_ms FLOAT,
    status VARCHAR(50),  -- 'success' or 'error'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_products_product_id ON products(product_id);
CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_products_active ON products(active);
CREATE INDEX idx_embeddings_product_id ON embeddings(product_id);
CREATE INDEX idx_search_logs_created_at ON search_logs(created_at DESC);

-- Materialized view for product statistics
CREATE MATERIALIZED VIEW IF NOT EXISTS product_stats AS
SELECT 
    COUNT(*) as total_products,
    COUNT(DISTINCT category) as total_categories,
    COUNT(CASE WHEN active THEN 1 END) as active_products,
    COUNT(CASE WHEN price IS NOT NULL THEN 1 END) as priced_products,
    MIN(price) as min_price,
    MAX(price) as max_price,
    AVG(price) as avg_price
FROM products;

-- View for easily querying products with embeddings
CREATE VIEW IF NOT EXISTS products_view AS
SELECT 
    p.product_id,
    p.name,
    p.description,
    p.image_url,
    p.category,
    p.price,
    e.faiss_index_position,
    p.indexed_at
FROM products p
LEFT JOIN embeddings e ON p.product_id = e.product_id
WHERE p.active = TRUE;
