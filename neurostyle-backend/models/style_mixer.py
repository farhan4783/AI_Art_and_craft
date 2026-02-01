"""
Style Mixing Module
Blend multiple artistic styles together
"""
import numpy as np
from typing import List, Dict, Tuple
import logging

from models.style_transfer import StyleTransferModel
from utils.image_utils import ImageProcessor

logger = logging.getLogger(__name__)


class StyleMixer:
    """
    Mix multiple artistic styles with adjustable weights
    """
    
    def __init__(self, style_transfer_model: StyleTransferModel = None):
        self.style_model = style_transfer_model or StyleTransferModel()
        self.image_processor = ImageProcessor()
    
    def mix_styles(self,
                   content_image: np.ndarray,
                   style_images: List[np.ndarray],
                   weights: List[float],
                   style_strength: float = 1.0) -> np.ndarray:
        """
        Mix multiple styles with specified weights
        
        Args:
            content_image: Content image to stylize
            style_images: List of style images
            weights: List of weights for each style (should sum to 1.0)
            style_strength: Overall style application strength
            
        Returns:
            Mixed styled image
        """
        if len(style_images) != len(weights):
            raise ValueError("Number of style images must match number of weights")
        
        # Normalize weights to sum to 1.0
        total_weight = sum(weights)
        if total_weight == 0:
            raise ValueError("Weights must sum to a non-zero value")
        
        normalized_weights = [w / total_weight for w in weights]
        
        logger.info(f"Mixing {len(style_images)} styles with weights: {normalized_weights}")
        
        # Apply each style transfer
        styled_images = []
        for i, (style_img, weight) in enumerate(zip(style_images, normalized_weights)):
            if weight > 0:  # Skip styles with zero weight
                styled = self.style_model.transfer_style(
                    content_image,
                    style_img,
                    style_strength=1.0  # Apply full strength, will blend later
                )
                styled_images.append((styled, weight))
                logger.info(f"Applied style {i+1}/{len(style_images)}")
        
        # Blend styled images based on weights
        if not styled_images:
            return content_image
        
        # Initialize with first styled image
        mixed_image = styled_images[0][0].astype(np.float32) * styled_images[0][1]
        
        # Add remaining styled images
        for styled_img, weight in styled_images[1:]:
            mixed_image += styled_img.astype(np.float32) * weight
        
        # Convert back to uint8
        mixed_image = np.clip(mixed_image, 0, 255).astype(np.uint8)
        
        # Apply overall style strength
        if style_strength < 1.0:
            mixed_image = (mixed_image * style_strength + 
                          content_image * (1 - style_strength)).astype(np.uint8)
        
        return mixed_image
    
    def interpolate_styles(self,
                          content_image: np.ndarray,
                          style_image_1: np.ndarray,
                          style_image_2: np.ndarray,
                          interpolation_factor: float = 0.5) -> np.ndarray:
        """
        Interpolate between two styles
        
        Args:
            content_image: Content image
            style_image_1: First style image
            style_image_2: Second style image
            interpolation_factor: Interpolation factor (0 = style 1, 1 = style 2)
            
        Returns:
            Interpolated styled image
        """
        # Clamp interpolation factor
        interpolation_factor = np.clip(interpolation_factor, 0, 1)
        
        # Calculate weights
        weight_1 = 1 - interpolation_factor
        weight_2 = interpolation_factor
        
        return self.mix_styles(
            content_image,
            [style_image_1, style_image_2],
            [weight_1, weight_2]
        )
    
    def create_style_gradient(self,
                             content_image: np.ndarray,
                             style_images: List[np.ndarray],
                             num_steps: int = 5) -> List[np.ndarray]:
        """
        Create a gradient of styles transitioning smoothly
        
        Args:
            content_image: Content image
            style_images: List of style images to transition through
            num_steps: Number of interpolation steps between each style
            
        Returns:
            List of images showing style gradient
        """
        if len(style_images) < 2:
            raise ValueError("Need at least 2 style images for gradient")
        
        gradient_images = []
        
        # Interpolate between consecutive style pairs
        for i in range(len(style_images) - 1):
            style_1 = style_images[i]
            style_2 = style_images[i + 1]
            
            for step in range(num_steps):
                factor = step / num_steps
                interpolated = self.interpolate_styles(
                    content_image, style_1, style_2, factor
                )
                gradient_images.append(interpolated)
        
        # Add final style
        final_styled = self.style_model.transfer_style(
            content_image, style_images[-1]
        )
        gradient_images.append(final_styled)
        
        return gradient_images
    
    def blend_with_original(self,
                           content_image: np.ndarray,
                           styled_image: np.ndarray,
                           blend_mode: str = 'normal',
                           opacity: float = 1.0) -> np.ndarray:
        """
        Blend styled image with original using different blend modes
        
        Args:
            content_image: Original content image
            styled_image: Styled image
            blend_mode: Blend mode ('normal', 'multiply', 'screen', 'overlay')
            opacity: Opacity of styled layer (0-1)
            
        Returns:
            Blended image
        """
        content_float = content_image.astype(np.float32) / 255.0
        styled_float = styled_image.astype(np.float32) / 255.0
        
        if blend_mode == 'normal':
            result = styled_float
        
        elif blend_mode == 'multiply':
            result = content_float * styled_float
        
        elif blend_mode == 'screen':
            result = 1 - (1 - content_float) * (1 - styled_float)
        
        elif blend_mode == 'overlay':
            # Overlay blend mode
            mask = content_float < 0.5
            result = np.where(
                mask,
                2 * content_float * styled_float,
                1 - 2 * (1 - content_float) * (1 - styled_float)
            )
        
        else:
            raise ValueError(f"Unknown blend mode: {blend_mode}")
        
        # Apply opacity
        result = result * opacity + content_float * (1 - opacity)
        
        # Convert back to uint8
        result = np.clip(result * 255, 0, 255).astype(np.uint8)
        
        return result
    
    def extract_style_palette(self, style_image: np.ndarray, n_colors: int = 5) -> np.ndarray:
        """
        Extract dominant color palette from style image
        
        Args:
            style_image: Style image
            n_colors: Number of colors to extract
            
        Returns:
            Array of dominant colors (n_colors, 3)
        """
        from sklearn.cluster import KMeans
        
        # Reshape image to list of pixels
        pixels = style_image.reshape(-1, 3)
        
        # Use KMeans to find dominant colors
        kmeans = KMeans(n_clusters=n_colors, random_state=42, n_init=10)
        kmeans.fit(pixels)
        
        # Get cluster centers (dominant colors)
        colors = kmeans.cluster_centers_.astype(np.uint8)
        
        return colors
