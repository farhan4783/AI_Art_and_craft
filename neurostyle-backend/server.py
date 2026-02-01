"""
NeuroStyle FastAPI Server
Main API server for neural style transfer
"""
from fastapi import FastAPI, File, UploadFile, Form, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional
import logging
import uuid
from pathlib import Path
import shutil
import asyncio

from config import settings
from models.style_transfer import StyleTransferModel, StylePresets
from models.video_processor import VideoProcessor
from models.style_mixer import StyleMixer
from utils.image_utils import ImageProcessor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description="Advanced AI-powered art style transfer and generation platform"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize models
style_transfer_model = StyleTransferModel()
video_processor = VideoProcessor(style_transfer_model)
style_mixer = StyleMixer(style_transfer_model)
image_processor = ImageProcessor()

# Mount static files
app.mount("/uploads", StaticFiles(directory=str(settings.UPLOAD_DIR)), name="uploads")


# Pydantic models
class StyleTransferRequest(BaseModel):
    style_strength: float = 1.0
    preserve_edges: bool = False
    preserve_colors: bool = False


class StyleMixRequest(BaseModel):
    weights: List[float]
    style_strength: float = 1.0


class VideoProcessRequest(BaseModel):
    style_strength: float = 1.0
    max_duration: Optional[int] = 60


# Helper functions
async def save_upload_file(upload_file: UploadFile, destination: Path) -> Path:
    """Save uploaded file to destination"""
    try:
        with destination.open("wb") as buffer:
            shutil.copyfileobj(upload_file.file, buffer)
        return destination
    finally:
        upload_file.file.close()


def generate_unique_filename(original_filename: str) -> str:
    """Generate unique filename with UUID"""
    suffix = Path(original_filename).suffix
    return f"{uuid.uuid4()}{suffix}"


# API Endpoints

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to NeuroStyle API",
        "version": settings.API_VERSION,
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": style_transfer_model.model is not None
    }


@app.get("/styles")
async def get_styles():
    """Get list of available preset styles"""
    return {
        "styles": StylePresets.get_style_list()
    }


@app.post("/transfer/image")
async def transfer_image_style(
    content_image: UploadFile = File(...),
    style_image: UploadFile = File(...),
    style_strength: float = Form(1.0),
    preserve_edges: bool = Form(False),
    preserve_colors: bool = Form(False)
):
    """
    Apply style transfer to a single image
    
    Args:
        content_image: Content image file
        style_image: Style image file
        style_strength: Style application strength (0-1)
        preserve_edges: Whether to preserve edges from content
        preserve_colors: Whether to preserve colors from content
        
    Returns:
        Stylized image file
    """
    try:
        logger.info(f"Processing style transfer request")
        
        # Save uploaded files
        content_filename = generate_unique_filename(content_image.filename)
        style_filename = generate_unique_filename(style_image.filename)
        
        content_path = settings.IMAGE_UPLOAD_DIR / content_filename
        style_path = settings.IMAGE_UPLOAD_DIR / style_filename
        
        await save_upload_file(content_image, content_path)
        await save_upload_file(style_image, style_path)
        
        # Load images
        content_img = image_processor.load_image(str(content_path), settings.MAX_IMAGE_SIZE)
        style_img = image_processor.load_image(str(style_path), settings.MAX_IMAGE_SIZE)
        
        # Apply style transfer
        stylized_img = style_transfer_model.transfer_style(
            content_img,
            style_img,
            style_strength=style_strength,
            preserve_edges=preserve_edges,
            preserve_colors=preserve_colors
        )
        
        # Save result
        output_filename = f"stylized_{content_filename}"
        output_path = settings.IMAGE_UPLOAD_DIR / output_filename
        image_processor.save_image(stylized_img, str(output_path))
        
        logger.info(f"Style transfer complete: {output_filename}")
        
        return FileResponse(
            output_path,
            media_type="image/jpeg",
            filename=output_filename
        )
        
    except Exception as e:
        logger.error(f"Style transfer failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/transfer/video")
async def transfer_video_style(
    background_tasks: BackgroundTasks,
    content_video: UploadFile = File(...),
    style_image: UploadFile = File(...),
    style_strength: float = Form(1.0),
    max_duration: int = Form(60)
):
    """
    Apply style transfer to a video
    
    Args:
        content_video: Video file
        style_image: Style image file
        style_strength: Style application strength
        max_duration: Maximum video duration to process (seconds)
        
    Returns:
        Processing job ID
    """
    try:
        logger.info(f"Processing video style transfer request")
        
        # Save uploaded files
        video_filename = generate_unique_filename(content_video.filename)
        style_filename = generate_unique_filename(style_image.filename)
        
        video_path = settings.VIDEO_UPLOAD_DIR / video_filename
        style_path = settings.IMAGE_UPLOAD_DIR / style_filename
        
        await save_upload_file(content_video, video_path)
        await save_upload_file(style_image, style_path)
        
        # Load style image
        style_img = image_processor.load_image(str(style_path), settings.MAX_IMAGE_SIZE)
        
        # Generate output filename
        output_filename = f"stylized_{video_filename}"
        output_path = settings.VIDEO_UPLOAD_DIR / output_filename
        
        # Process video (this will take time)
        video_processor.process_video(
            str(video_path),
            style_img,
            str(output_path),
            style_strength=style_strength,
            max_duration=max_duration
        )
        
        logger.info(f"Video processing complete: {output_filename}")
        
        return FileResponse(
            output_path,
            media_type="video/mp4",
            filename=output_filename
        )
        
    except Exception as e:
        logger.error(f"Video processing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/mix/styles")
async def mix_multiple_styles(
    content_image: UploadFile = File(...),
    style_images: List[UploadFile] = File(...),
    weights: str = Form(...),  # JSON string of weights
    style_strength: float = Form(1.0)
):
    """
    Mix multiple styles with specified weights
    
    Args:
        content_image: Content image file
        style_images: List of style image files
        weights: JSON string of weights for each style
        style_strength: Overall style strength
        
    Returns:
        Mixed styled image
    """
    try:
        import json
        
        logger.info(f"Processing style mixing request with {len(style_images)} styles")
        
        # Parse weights
        weight_list = json.loads(weights)
        
        if len(style_images) != len(weight_list):
            raise HTTPException(
                status_code=400,
                detail="Number of style images must match number of weights"
            )
        
        # Save content image
        content_filename = generate_unique_filename(content_image.filename)
        content_path = settings.IMAGE_UPLOAD_DIR / content_filename
        await save_upload_file(content_image, content_path)
        
        # Load content image
        content_img = image_processor.load_image(str(content_path), settings.MAX_IMAGE_SIZE)
        
        # Load style images
        style_imgs = []
        for style_img_file in style_images:
            style_filename = generate_unique_filename(style_img_file.filename)
            style_path = settings.IMAGE_UPLOAD_DIR / style_filename
            await save_upload_file(style_img_file, style_path)
            
            style_img = image_processor.load_image(str(style_path), settings.MAX_IMAGE_SIZE)
            style_imgs.append(style_img)
        
        # Mix styles
        mixed_img = style_mixer.mix_styles(
            content_img,
            style_imgs,
            weight_list,
            style_strength=style_strength
        )
        
        # Save result
        output_filename = f"mixed_{content_filename}"
        output_path = settings.IMAGE_UPLOAD_DIR / output_filename
        image_processor.save_image(mixed_img, str(output_path))
        
        logger.info(f"Style mixing complete: {output_filename}")
        
        return FileResponse(
            output_path,
            media_type="image/jpeg",
            filename=output_filename
        )
        
    except Exception as e:
        logger.error(f"Style mixing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/video/info")
async def get_video_info(video_path: str):
    """Get video metadata"""
    try:
        info = video_processor.get_video_info(video_path)
        return info
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Starting NeuroStyle API server on {settings.API_HOST}:{settings.API_PORT}")
    uvicorn.run(
        app,
        host=settings.API_HOST,
        port=settings.API_PORT,
        log_level="info"
    )
