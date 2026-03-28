"""
FAISS index management for similarity search
"""
import json
import numpy as np
import faiss
from typing import Dict, List, Tuple
from pathlib import Path


class FAISSIndex:
    """
    FAISS index wrapper for efficient similarity search
    """
    
    def __init__(self, embedding_dim: int, index_path: str = None):
        """
        Initialize FAISS index
        
        Args:
            embedding_dim: Dimension of embeddings
            index_path: Path to save/load index
        """
        self.embedding_dim = embedding_dim
        self.index_path = index_path
        self.index = None
        self.product_mapping = {}  # Maps index position to product_id
        self.reverse_mapping = {}  # Maps product_id to index position
        self.indexed_count = 0
        
    def create(self) -> None:
        """Create a new FAISS index"""
        # Use IndexFlatIP for cosine similarity (inner product on normalized vectors)
        self.index = faiss.IndexFlatIP(self.embedding_dim)
        self.indexed_count = 0
        print(f"✓ Created new FAISS index with dimension: {self.embedding_dim}")
    
    def load(self) -> bool:
        """
        Load FAISS index from disk
        
        Returns:
            True if loaded successfully, False if file doesn't exist
        """
        if not self.index_path:
            return False
        
        index_file = Path(self.index_path)
        mapping_file = Path(str(self.index_path).replace(".faiss", "_mapping.json"))
        
        if not index_file.exists():
            print(f"⚠ Index file not found: {self.index_path}")
            return False
        
        try:
            self.index = faiss.read_index(str(index_file))
            self.indexed_count = self.index.ntotal
            
            # Load mappings
            if mapping_file.exists():
                with open(mapping_file, "r") as f:
                    mapping_data = json.load(f)
                    self.product_mapping = {int(k): v for k, v in mapping_data.get("product_mapping", {}).items()}
                    self.reverse_mapping = mapping_data.get("reverse_mapping", {})
            
            print(f"✓ Loaded FAISS index with {self.indexed_count} embeddings")
            return True
        
        except Exception as e:
            print(f"✗ Failed to load FAISS index: {str(e)}")
            return False
    
    def save(self) -> None:
        """Save FAISS index and mappings to disk"""
        if not self.index_path or self.index is None:
            return
        
        try:
            index_file = Path(self.index_path)
            index_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Save index
            faiss.write_index(self.index, str(index_file))
            
            # Save mappings
            mapping_file = Path(str(self.index_path).replace(".faiss", "_mapping.json"))
            mapping_data = {
                "product_mapping": {str(k): v for k, v in self.product_mapping.items()},
                "reverse_mapping": self.reverse_mapping
            }
            
            with open(mapping_file, "w") as f:
                json.dump(mapping_data, f, indent=2)
            
            print(f"✓ Saved FAISS index to {self.index_path}")
            print(f"✓ Saved product mapping to {mapping_file}")
        
        except Exception as e:
            print(f"✗ Failed to save FAISS index: {str(e)}")
    
    def add_embedding(self, embedding: np.ndarray, product_id: str) -> int:
        """
        Add single embedding to index
        
        Args:
            embedding: Embedding vector (1 x embedding_dim)
            product_id: Product identifier
            
        Returns:
            Index position of added embedding
        """
        if self.index is None:
            raise RuntimeError("Index not created. Call create() first.")
        
        # Ensure embedding is float32 and 2D
        embedding = np.array(embedding, dtype=np.float32)
        if embedding.ndim == 1:
            embedding = embedding.reshape(1, -1)
        
        # Add to FAISS index
        self.index.add(embedding)
        idx = self.index.ntotal - 1
        
        # Update mappings
        self.product_mapping[idx] = product_id
        self.reverse_mapping[product_id] = idx
        self.indexed_count += 1
        
        return idx
    
    def add_embeddings_batch(self, embeddings: np.ndarray, product_ids: List[str]) -> List[int]:
        """
        Add multiple embeddings to index
        
        Args:
            embeddings: Batch of embeddings (batch_size x embedding_dim)
            product_ids: List of product identifiers
            
        Returns:
            List of index positions
        """
        if self.index is None:
            raise RuntimeError("Index not created. Call create() first.")
        
        if len(embeddings) != len(product_ids):
            raise ValueError("Embeddings and product_ids must have same length")
        
        # Ensure embeddings are float32
        embeddings = np.array(embeddings, dtype=np.float32)
        
        # Add to FAISS index
        self.index.add(embeddings)
        
        # Update mappings
        start_idx = self.index.ntotal - len(embeddings)
        indices = []
        
        for i, product_id in enumerate(product_ids):
            idx = start_idx + i
            self.product_mapping[idx] = product_id
            self.reverse_mapping[product_id] = idx
            indices.append(idx)
        
        self.indexed_count = self.index.ntotal
        return indices
    
    def search(self, query_embedding: np.ndarray, k: int = 10) -> Tuple[List[str], List[float]]:
        """
        Search for similar embeddings
        
        Args:
            query_embedding: Query embedding (1 x embedding_dim)
            k: Number of results to return
            
        Returns:
            Tuple of (product_ids, similarity_scores)
        """
        if self.index is None or self.indexed_count == 0:
            return [], []
        
        # Ensure query is float32 and 2D
        query_embedding = np.array(query_embedding, dtype=np.float32)
        if query_embedding.ndim == 1:
            query_embedding = query_embedding.reshape(1, -1)
        
        # Limit k to available embeddings
        k = min(k, self.indexed_count)
        
        # Search FAISS index (returns distances and indices)
        distances, indices = self.index.search(query_embedding, k)
        
        # Convert to product IDs and scores
        product_ids = []
        scores = []
        
        for idx, distance in zip(indices[0], distances[0]):
            if idx >= 0:  # -1 indicates invalid result
                product_id = self.product_mapping.get(int(idx))
                if product_id:
                    product_ids.append(product_id)
                    # Convert distance to similarity score (already normalized for cosine)
                    scores.append(float(distance))
        
        return product_ids, scores
    
    def remove_product(self, product_id: str) -> bool:
        """
        Remove a product from the index (by recreating without it)
        
        Args:
            product_id: Product ID to remove
            
        Returns:
            True if removed, False if product not found
        """
        if product_id not in self.reverse_mapping:
            return False
        
        # Get current embeddings
        embeddings = faiss.downcast_index(self.index).reconstruct_n(0, self.index.ntotal)
        
        # Get all product IDs except the one to remove
        remaining_indices = [idx for idx in range(self.index.ntotal) 
                           if self.product_mapping.get(idx) != product_id]
        
        # Recreate index
        self.create()
        
        if remaining_indices:
            remaining_embeddings = embeddings[remaining_indices]
            remaining_product_ids = [self.product_mapping[idx] for idx in remaining_indices]
            self.add_embeddings_batch(remaining_embeddings, remaining_product_ids)
        
        del self.reverse_mapping[product_id]
        return True
    
    def clear(self) -> None:
        """Clear the entire index"""
        self.create()
        self.product_mapping.clear()
        self.reverse_mapping.clear()
        self.indexed_count = 0
        print("✓ Index cleared")
    
    def get_stats(self) -> Dict:
        """Get index statistics"""
        return {
            "indexed_count": self.indexed_count,
            "embedding_dim": self.embedding_dim,
            "index_type": type(self.index).__name__ if self.index else None
        }


# Global FAISS instance
_faiss_instance = None


def get_faiss_index(embedding_dim: int, index_path: str = None) -> FAISSIndex:
    """
    Get or create global FAISS instance (singleton pattern)
    """
    global _faiss_instance
    if _faiss_instance is None:
        _faiss_instance = FAISSIndex(embedding_dim, index_path)
        # Try to load existing index, or create new one
        if not _faiss_instance.load():
            _faiss_instance.create()
    return _faiss_instance
