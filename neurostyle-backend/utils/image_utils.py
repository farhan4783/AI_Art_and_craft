"""
Image processing utilities for NeuroStyle
"""
import numpy as np
from PIL import Image
import cv2
from typing import Tuple, Optional
import io


class ImageProcessor:
    """Handles image preprocessing and postprocessing operations"""
    
    @staticmethod
    def load_image(image_path: str, max_size: Optional[int] = None) -> np.ndarray:
        """
        Load image from file path and convert to numpy array
        
        Args:
            image_path: Path to image file
            max_size: Maximum dimension size (will resize if larger)
            
        Returns:
            Image as numpy array (H, W, C) in RGB format
        """
        img = Image.open(image_path).convert('RGB')
        
        if max_size:
            img = ImageProcessor.resize_image(img, max_size)
        
        return np.array(img)
    
    @staticmethod
    def load_image_from_bytes(image_bytes: bytes, max_size: Optional[int] = None) -> np.ndarray:
        """
        Load image from bytes and convert to numpy array
        
        Args:
            image_bytes: Image data as bytes
            max_size: Maximum dimension size
            
        Returns:
            Image as numpy array
        """
        img = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        
        if max_size:
            img = ImageProcessor.resize_image(img, max_size)
        
        return np.array(img)
    
    @staticmethod
    def resize_image(img: Image.Image, max_size: int) -> Image.Image:
        """
        Resize image maintaining aspect ratio
        
        Args:
            img: PIL Image
            max_size: Maximum dimension
            
        Returns:
            Resized PIL Image
        """
        width, height = img.size
        
        if max(width, height) <= max_size:
            return img
        
        if width > height:
            new_width = max_size
            new_height = int(height * (max_size / width))
        else:
            new_height = max_size
            new_width = int(width * (max_size / height))
        
        return img.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    @staticmethod
    def normalize_image(img: np.ndarray) -> np.ndarray:
        """
        Normalize image to [0, 1] range
        
        Args:
            img: Image array
            
        Returns:
            Normalized image
        """
        return img.astype(np.float32) / 255.0
    
    @staticmethod
    def denormalize_image(img: np.ndarray) -> np.ndarray:
        """
        Denormalize image from [0, 1] to [0, 255]
        
        Args:
            img: Normalized image array
            
        Returns:
            Denormalized image
        """
        img = np.clip(img, 0, 1)
        return (img * 255.0).astype(np.uint8)
    
    @staticmethod
    def save_image(img: np.ndarray, output_path: str, quality: int = 95):
        """
        Save image to file
        
        Args:
            img: Image array (H, W, C)
            output_path: Output file path
            quality: JPEG quality (1-100)
        """
        if img.dtype == np.float32 or img.dtype == np.float64:
            img = ImageProcessor.denormalize_image(img)
        
        pil_img = Image.fromarray(img)
        pil_img.save(output_path, quality=quality, optimize=True)
    
    @staticmethod
    def image_to_bytes(img: np.ndarray, format: str = 'JPEG', quality: int = 95) -> bytes:
        """
        Convert image array to bytes
        
        Args:
            img: Image array
            format: Output format (JPEG, PNG, etc.)
            quality: Quality for JPEG
            
        Returns:
            Image as bytes
        """
        if img.dtype == np.float32 or img.dtype == np.float64:
            img = ImageProcessor.denormalize_image(img)
        
        pil_img = Image.fromarray(img)
        buffer = io.BytesIO()
        pil_img.save(buffer, format=format, quality=quality)
        return buffer.getvalue()
    
    @staticmethod
    def apply_edge_preservation(content_img: np.ndarray, styled_img: np.ndarray, 
                                strength: float = 0.3) -> np.ndarray:
        """
        Preserve edges from content image in styled image
        
        Args:
            content_img: Original content image
            styled_img: Styled image
            strength: Edge preservation strength (0-1)
            
        Returns:
            Edge-preserved styled image
        """
        # Convert to grayscale for edge detection
        content_gray = cv2.cvtColor(content_img, cv2.COLOR_RGB2GRAY)
        
        # Detect edges using Canny
        edges = cv2.Canny(content_gray, 100, 200)
        edges = edges.astype(np.float32) / 255.0
        edges = np.expand_dims(edges, axis=-1)
        
        # Blend based on edge strength
        result = styled_img * (1 - edges * strength) + content_img * (edges * strength)
        
        return result.astype(np.uint8)
    
    @staticmethod
    def adjust_color_balance(img: np.ndarray, content_img: np.ndarray, 
                            strength: float = 0.5) -> np.ndarray:
        """
        Adjust color balance of styled image to match content image
        
        Args:
            img: Styled image
            content_img: Original content image
            strength: Adjustment strength (0-1)
            
        Returns:
            Color-adjusted image
        """
        # Convert to LAB color space
        img_lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB).astype(np.float32)
        content_lab = cv2.cvtColor(content_img, cv2.COLOR_RGB2LAB).astype(np.float32)
        
        # Transfer color statistics
        for i in range(3):
            img_mean, img_std = img_lab[:, :, i].mean(), img_lab[:, :, i].std()
            content_mean, content_std = content_lab[:, :, i].mean(), content_lab[:, :, i].std()
            
            # Adjust channel
            img_lab[:, :, i] = ((img_lab[:, :, i] - img_mean) * 
                               (content_std / (img_std + 1e-6)) * strength + 
                               content_mean * strength + img_mean * (1 - strength))
        
        # Convert back to RGB
        img_lab = np.clip(img_lab, 0, 255).astype(np.uint8)
        return cv2.cvtColor(img_lab, cv2.COLOR_LAB2RGB)
    
    @staticmethod
    def create_comparison_image(img1: np.ndarray, img2: np.ndarray, 
                               vertical: bool = False) -> np.ndarray:
        """
        Create side-by-side comparison image
        
        Args:
            img1: First image
            img2: Second image
            vertical: If True, stack vertically; otherwise horizontally
            
        Returns:
            Combined comparison image
        """
        if vertical:
            return np.vstack([img1, img2])
        else:
            return np.hstack([img1, img2])
