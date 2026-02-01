"""
Neural Style Transfer Model Implementation
Supports both fast style transfer and arbitrary style transfer
"""
import torch
import torch.nn as nn
import torchvision.transforms as transforms
import torchvision.models as models
import tensorflow as tf
import tensorflow_hub as hub
import numpy as np
from pathlib import Path
from typing import Optional, Tuple
import logging

from config import settings
from utils.image_utils import ImageProcessor

logger = logging.getLogger(__name__)


class StyleTransferModel:
    """
    Neural Style Transfer using TensorFlow Hub's arbitrary style transfer model
    """
    
    def __init__(self):
        self.model = None
        self.device = self._get_device()
        self.image_processor = ImageProcessor()
        self._load_model()
    
    def _get_device(self) -> str:
        """Determine the best available device"""
        if torch.cuda.is_available():
            return "cuda"
        return "cpu"
    
    def _load_model(self):
        """Load the TensorFlow Hub style transfer model"""
        try:
            logger.info("Loading style transfer model from TensorFlow Hub...")
            self.model = hub.load(settings.STYLE_TRANSFER_MODEL_URL)
            logger.info("Style transfer model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load style transfer model: {e}")
            raise
    
    def transfer_style(self, 
                      content_image: np.ndarray,
                      style_image: np.ndarray,
                      style_strength: float = 1.0,
                      preserve_edges: bool = False,
                      preserve_colors: bool = False) -> np.ndarray:
        """
        Apply style transfer to content image
        
        Args:
            content_image: Content image as numpy array (H, W, C)
            style_image: Style image as numpy array (H, W, C)
            style_strength: Strength of style application (0-1)
            preserve_edges: Whether to preserve edges from content
            preserve_colors: Whether to preserve colors from content
            
        Returns:
            Stylized image as numpy array
        """
        try:
            # Normalize images
            content_normalized = self.image_processor.normalize_image(content_image)
            style_normalized = self.image_processor.normalize_image(style_image)
            
            # Add batch dimension and convert to tensor
            content_tensor = tf.convert_to_tensor(content_normalized[np.newaxis, ...], dtype=tf.float32)
            style_tensor = tf.convert_to_tensor(style_normalized[np.newaxis, ...], dtype=tf.float32)
            
            # Apply style transfer
            stylized_tensor = self.model(content_tensor, style_tensor)[0]
            
            # Convert back to numpy
            stylized_image = stylized_tensor.numpy()[0]
            
            # Denormalize
            stylized_image = self.image_processor.denormalize_image(stylized_image)
            
            # Apply style strength
            if style_strength < 1.0:
                stylized_image = (stylized_image * style_strength + 
                                content_image * (1 - style_strength)).astype(np.uint8)
            
            # Preserve edges if requested
            if preserve_edges:
                stylized_image = self.image_processor.apply_edge_preservation(
                    content_image, stylized_image, strength=0.3
                )
            
            # Preserve colors if requested
            if preserve_colors:
                stylized_image = self.image_processor.adjust_color_balance(
                    stylized_image, content_image, strength=0.5
                )
            
            return stylized_image
            
        except Exception as e:
            logger.error(f"Style transfer failed: {e}")
            raise
    
    def batch_transfer(self,
                      content_images: list[np.ndarray],
                      style_image: np.ndarray,
                      style_strength: float = 1.0) -> list[np.ndarray]:
        """
        Apply style transfer to multiple content images
        
        Args:
            content_images: List of content images
            style_image: Style image
            style_strength: Style application strength
            
        Returns:
            List of stylized images
        """
        results = []
        for content_img in content_images:
            stylized = self.transfer_style(content_img, style_image, style_strength)
            results.append(stylized)
        return results


class FastStyleTransfer(nn.Module):
    """
    Fast Neural Style Transfer using PyTorch
    Optimized for real-time processing
    """
    
    def __init__(self):
        super(FastStyleTransfer, self).__init__()
        
        # Encoder
        self.encoder = nn.Sequential(
            self._conv_layer(3, 32, 9, 1),
            self._conv_layer(32, 64, 3, 2),
            self._conv_layer(64, 128, 3, 2),
        )
        
        # Residual blocks
        self.residual_blocks = nn.Sequential(
            *[self._residual_block(128) for _ in range(5)]
        )
        
        # Decoder
        self.decoder = nn.Sequential(
            self._upsample_layer(128, 64, 3, 2),
            self._upsample_layer(64, 32, 3, 2),
            nn.Conv2d(32, 3, 9, stride=1, padding=4),
            nn.Tanh()
        )
    
    def _conv_layer(self, in_channels, out_channels, kernel_size, stride):
        """Convolutional layer with instance normalization"""
        return nn.Sequential(
            nn.Conv2d(in_channels, out_channels, kernel_size, stride, padding=kernel_size//2),
            nn.InstanceNorm2d(out_channels),
            nn.ReLU(inplace=True)
        )
    
    def _residual_block(self, channels):
        """Residual block"""
        return nn.Sequential(
            nn.Conv2d(channels, channels, 3, stride=1, padding=1),
            nn.InstanceNorm2d(channels),
            nn.ReLU(inplace=True),
            nn.Conv2d(channels, channels, 3, stride=1, padding=1),
            nn.InstanceNorm2d(channels)
        )
    
    def _upsample_layer(self, in_channels, out_channels, kernel_size, stride):
        """Upsampling layer"""
        return nn.Sequential(
            nn.ConvTranspose2d(in_channels, out_channels, kernel_size, stride, 
                             padding=1, output_padding=1),
            nn.InstanceNorm2d(out_channels),
            nn.ReLU(inplace=True)
        )
    
    def forward(self, x):
        """Forward pass"""
        x = self.encoder(x)
        x = self.residual_blocks(x)
        x = self.decoder(x)
        return x


class StylePresets:
    """Predefined artistic styles"""
    
    STYLES = {
        "vangogh_starry_night": "Famous Van Gogh's Starry Night style",
        "picasso_cubism": "Picasso's cubist style",
        "monet_impressionism": "Monet's impressionist style",
        "kandinsky_abstract": "Kandinsky's abstract style",
        "hokusai_wave": "Hokusai's Great Wave style",
        "munch_scream": "Edvard Munch's The Scream style",
        "klimt_golden": "Gustav Klimt's golden style",
        "pollock_abstract": "Jackson Pollock's abstract expressionism",
        "pop_art": "Pop art style",
        "cyberpunk": "Cyberpunk neon style",
        "watercolor": "Watercolor painting style",
        "oil_painting": "Oil painting style",
    }
    
    @classmethod
    def get_style_list(cls) -> list[dict]:
        """Get list of available styles"""
        return [
            {"id": style_id, "name": style_id.replace("_", " ").title(), 
             "description": desc}
            for style_id, desc in cls.STYLES.items()
        ]
