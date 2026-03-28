"""
Image processing utilities
"""
import io
from pathlib import Path
from typing import Union, Tuple
import torch
import torchvision.transforms as transforms
from PIL import Image
import numpy as np


class ImageProcessor:
    """
    Image preprocessing for CLIP model
    """
    
    VALID_FORMATS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
    
    def __init__(self, image_size: int = 224):
        """
        Initialize image processor
        
        Args:
            image_size: Target image size
        """
        self.image_size = image_size
        self.transform = transforms.Compose([
            transforms.Resize((image_size, image_size)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.48145466, 0.4578275, 0.40821073],
                std=[0.26862954, 0.26130258, 0.27577711]
            )
        ])
    
    def load_image(self, image_path: Union[str, Path]) -> Image.Image:
        """
        Load image from file path
        
        Args:
            image_path: Path to image file
            
        Returns:
            PIL Image object
        """
        image_path = Path(image_path)
        
        if not image_path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")
        
        if image_path.suffix.lower() not in self.VALID_FORMATS:
            raise ValueError(f"Unsupported image format: {image_path.suffix}")
        
        try:
            image = Image.open(image_path).convert("RGB")
            return image
        except Exception as e:
            raise RuntimeError(f"Failed to load image: {str(e)}")
    
    def load_image_from_bytes(self, image_bytes: bytes) -> Image.Image:
        """
        Load image from bytes
        
        Args:
            image_bytes: Image data as bytes
            
        Returns:
            PIL Image object
        """
        try:
            image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
            return image
        except Exception as e:
            raise RuntimeError(f"Failed to load image from bytes: {str(e)}")
    
    def preprocess(self, image: Union[Image.Image, str, Path, bytes]) -> torch.Tensor:
        """
        Preprocess image for CLIP model
        
        Args:
            image: PIL Image, file path, or bytes
            
        Returns:
            Preprocessed image tensor
        """
        if isinstance(image, (str, Path)):
            image = self.load_image(image)
        elif isinstance(image, bytes):
            image = self.load_image_from_bytes(image)
        elif not isinstance(image, Image.Image):
            raise TypeError(f"Invalid image type: {type(image)}")
        
        return self.transform(image).unsqueeze(0)  # Add batch dimension
    
    def preprocess_batch(self, images: list[Union[Image.Image, str, Path, bytes]]) -> torch.Tensor:
        """
        Preprocess multiple images
        
        Args:
            images: List of images (PIL Image, file path, or bytes)
            
        Returns:
            Stack of preprocessed tensors (batch_size x 3 x H x W)
        """
        processed = []
        for image in images:
            processed.append(self.preprocess(image).squeeze(0))
        
        return torch.stack(processed)
    
    def resize_image(self, image: Image.Image, max_size: Tuple[int, int] = (512, 512)) -> Image.Image:
        """
        Resize image while maintaining aspect ratio
        
        Args:
            image: PIL Image
            max_size: Maximum size
            
        Returns:
            Resized image
        """
        image.thumbnail(max_size, Image.Resampling.LANCZOS)
        return image


# Global image processor instance
_processor_instance = None


def get_image_processor(image_size: int = 224) -> ImageProcessor:
    """
    Get or create global image processor instance
    """
    global _processor_instance
    if _processor_instance is None:
        _processor_instance = ImageProcessor(image_size)
    return _processor_instance
