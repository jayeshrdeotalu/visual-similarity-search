"""
CLIP model for generating image embeddings
"""
import os
import torch
import pickle
from typing import Tuple
from pathlib import Path
import open_clip


class CLIPEmbedder:
    """
    CLIP model wrapper for generating image embeddings
    """
    
    def __init__(self, model_name: str = "ViT-B/32", device: str = "cpu"):
        """
        Initialize CLIP model
        
        Args:
            model_name: CLIP model variant (e.g., ViT-B/32, ViT-L/14)
            device: Device to load model on (cuda or cpu)
        """
        self.model_name = model_name
        self.device = device
        self.model = None
        self.tokenizer = None
        self.embedding_dim = None
        
    def load(self) -> None:
        """Load CLIP model and tokenizer"""
        try:
            model, _, preprocess = open_clip.create_model_and_transforms(
                self.model_name.replace("/", "-"),
                pretrained="openai",
                device=self.device
            )
            self.model = model
            self.preprocess = preprocess
            self.tokenizer = open_clip.get_tokenizer(self.model_name.replace("/", "-"))
            
            # Get embedding dimension
            with torch.no_grad():
                dummy_input = torch.randn(1, 3, 224, 224).to(self.device)
                output = self.model.encode_image(dummy_input)
                self.embedding_dim = output.shape[1]
            
            print(f"✓ CLIP model loaded: {self.model_name} on {self.device}")
            print(f"  Embedding dimension: {self.embedding_dim}")
            
        except Exception as e:
            raise RuntimeError(f"Failed to load CLIP model: {str(e)}")
    
    def encode_image(self, image: torch.Tensor) -> torch.Tensor:
        """
        Encode an image to embedding vector
        
        Args:
            image: Preprocessed image tensor
            
        Returns:
            Normalized embedding vector (1 x embedding_dim)
        """
        if self.model is None:
            raise RuntimeError("Model not loaded. Call load() first.")
        
        with torch.no_grad():
            embedding = self.model.encode_image(image)
            # Normalize embedding
            embedding = embedding / (embedding.norm(dim=1, keepdim=True) + 1e-6)
        
        return embedding
    
    def encode_images_batch(self, images: list[torch.Tensor]) -> torch.Tensor:
        """
        Encode multiple images in a batch
        
        Args:
            images: List of preprocessed image tensors
            
        Returns:
            Stack of normalized embeddings (batch_size x embedding_dim)
        """
        if self.model is None:
            raise RuntimeError("Model not loaded. Call load() first.")
        
        batch = torch.stack(images)
        
        with torch.no_grad():
            embeddings = self.model.encode_image(batch)
            # Normalize embeddings
            embeddings = embeddings / (embeddings.norm(dim=1, keepdim=True) + 1e-6)
        
        return embeddings
    
    def encode_text(self, text: str) -> torch.Tensor:
        """
        Encode text to embedding vector (for hybrid search)
        
        Args:
            text: Text query
            
        Returns:
            Normalized embedding vector
        """
        if self.model is None:
            raise RuntimeError("Model not loaded. Call load() first.")
        
        tokens = self.tokenizer(text).to(self.device)
        
        with torch.no_grad():
            embedding = self.model.encode_text(tokens)
            embedding = embedding / (embedding.norm(dim=1, keepdim=True) + 1e-6)
        
        return embedding.cpu().numpy().astype("float32")
    
    def get_embedding_dim(self) -> int:
        """Get embedding dimension"""
        if self.embedding_dim is None:
            raise RuntimeError("Model not loaded. Call load() first.")
        return self.embedding_dim
    
    def __del__(self):
        """Cleanup"""
        if self.model is not None:
            del self.model
            torch.cuda.empty_cache()


# Global CLIP instance
_clip_instance = None


def get_clip_model(model_name: str = "ViT-B/32", device: str = "cpu") -> CLIPEmbedder:
    """
    Get or create global CLIP instance (singleton pattern)
    """
    global _clip_instance
    if _clip_instance is None:
        _clip_instance = CLIPEmbedder(model_name, device)
        _clip_instance.load()
    return _clip_instance
