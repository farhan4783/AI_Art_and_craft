"""
Video Style Transfer Processor
Handles frame-by-frame style transfer for videos
"""
import cv2
import numpy as np
from pathlib import Path
from typing import Optional, Callable
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
import tempfile
import shutil

from models.style_transfer import StyleTransferModel
from utils.image_utils import ImageProcessor

logger = logging.getLogger(__name__)


class VideoProcessor:
    """
    Process videos with style transfer frame by frame
    """
    
    def __init__(self, style_transfer_model: Optional[StyleTransferModel] = None):
        self.style_model = style_transfer_model or StyleTransferModel()
        self.image_processor = ImageProcessor()
    
    def extract_frames(self, video_path: str, max_frames: Optional[int] = None) -> tuple[list[np.ndarray], dict]:
        """
        Extract frames from video
        
        Args:
            video_path: Path to video file
            max_frames: Maximum number of frames to extract
            
        Returns:
            Tuple of (frames list, video info dict)
        """
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")
        
        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        video_info = {
            'fps': fps,
            'width': width,
            'height': height,
            'total_frames': total_frames,
            'duration': total_frames / fps if fps > 0 else 0
        }
        
        frames = []
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Convert BGR to RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frames.append(frame_rgb)
            
            frame_count += 1
            if max_frames and frame_count >= max_frames:
                break
        
        cap.release()
        logger.info(f"Extracted {len(frames)} frames from video")
        
        return frames, video_info
    
    def process_video(self,
                     video_path: str,
                     style_image: np.ndarray,
                     output_path: str,
                     style_strength: float = 1.0,
                     max_duration: Optional[int] = None,
                     progress_callback: Optional[Callable[[int, int], None]] = None) -> str:
        """
        Apply style transfer to entire video
        
        Args:
            video_path: Input video path
            style_image: Style image to apply
            output_path: Output video path
            style_strength: Style application strength
            max_duration: Maximum video duration in seconds
            progress_callback: Callback function for progress updates (current, total)
            
        Returns:
            Path to output video
        """
        logger.info(f"Processing video: {video_path}")
        
        # Extract frames
        frames, video_info = self.extract_frames(video_path)
        
        # Limit frames based on max duration
        if max_duration:
            max_frames = int(video_info['fps'] * max_duration)
            frames = frames[:max_frames]
        
        total_frames = len(frames)
        logger.info(f"Processing {total_frames} frames at {video_info['fps']} fps")
        
        # Process frames
        styled_frames = []
        for i, frame in enumerate(frames):
            try:
                styled_frame = self.style_model.transfer_style(
                    frame, style_image, style_strength
                )
                styled_frames.append(styled_frame)
                
                if progress_callback:
                    progress_callback(i + 1, total_frames)
                
                if (i + 1) % 10 == 0:
                    logger.info(f"Processed {i + 1}/{total_frames} frames")
                    
            except Exception as e:
                logger.error(f"Error processing frame {i}: {e}")
                # Use original frame if processing fails
                styled_frames.append(frame)
        
        # Create output video
        self._create_video(
            styled_frames,
            output_path,
            video_info['fps'],
            (video_info['width'], video_info['height'])
        )
        
        # Try to copy audio from original video
        self._copy_audio(video_path, output_path)
        
        logger.info(f"Video processing complete: {output_path}")
        return output_path
    
    def _create_video(self, frames: list[np.ndarray], output_path: str, 
                     fps: float, size: tuple[int, int]):
        """
        Create video from frames
        
        Args:
            frames: List of frame arrays
            output_path: Output video path
            fps: Frames per second
            size: Video size (width, height)
        """
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, size)
        
        for frame in frames:
            # Convert RGB to BGR for OpenCV
            frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            out.write(frame_bgr)
        
        out.release()
        logger.info(f"Video created: {output_path}")
    
    def _copy_audio(self, source_video: str, target_video: str):
        """
        Copy audio from source video to target video using ffmpeg
        
        Args:
            source_video: Source video with audio
            target_video: Target video without audio
        """
        try:
            import subprocess
            
            # Create temporary file for video with audio
            temp_output = target_video.replace('.mp4', '_with_audio.mp4')
            
            # Use ffmpeg to copy audio
            cmd = [
                'ffmpeg', '-y',
                '-i', target_video,
                '-i', source_video,
                '-c:v', 'copy',
                '-c:a', 'aac',
                '-map', '0:v:0',
                '-map', '1:a:0',
                '-shortest',
                temp_output
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            
            # Replace original with audio version
            shutil.move(temp_output, target_video)
            logger.info("Audio copied successfully")
            
        except Exception as e:
            logger.warning(f"Could not copy audio: {e}")
            # Continue without audio
    
    def process_frames_parallel(self,
                               frames: list[np.ndarray],
                               style_image: np.ndarray,
                               style_strength: float = 1.0,
                               max_workers: int = 4) -> list[np.ndarray]:
        """
        Process frames in parallel for faster processing
        
        Args:
            frames: List of frames
            style_image: Style image
            style_strength: Style strength
            max_workers: Number of parallel workers
            
        Returns:
            List of styled frames
        """
        styled_frames = [None] * len(frames)
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_index = {
                executor.submit(
                    self.style_model.transfer_style,
                    frame, style_image, style_strength
                ): i
                for i, frame in enumerate(frames)
            }
            
            for future in as_completed(future_to_index):
                index = future_to_index[future]
                try:
                    styled_frames[index] = future.result()
                except Exception as e:
                    logger.error(f"Error processing frame {index}: {e}")
                    styled_frames[index] = frames[index]
        
        return styled_frames
    
    def get_video_info(self, video_path: str) -> dict:
        """
        Get video metadata
        
        Args:
            video_path: Path to video
            
        Returns:
            Dictionary with video information
        """
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")
        
        info = {
            'fps': cap.get(cv2.CAP_PROP_FPS),
            'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            'total_frames': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
        }
        
        info['duration'] = info['total_frames'] / info['fps'] if info['fps'] > 0 else 0
        
        cap.release()
        return info
