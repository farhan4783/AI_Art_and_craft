"""
Configuration settings for NeuroStyle backend
"""
from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    # API Settings
    API_TITLE: str = "NeuroStyle API"
    API_VERSION: str = "1.0.0"
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    # CORS Settings
    CORS_ORIGINS: list = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
    ]
    
    # File Upload Settings
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50MB
    ALLOWED_IMAGE_EXTENSIONS: set = {".jpg", ".jpeg", ".png", ".webp"}
    ALLOWED_VIDEO_EXTENSIONS: set = {".mp4", ".avi", ".mov", ".mkv"}
    
    # Directory Settings
    BASE_DIR: Path = Path(__file__).parent
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    IMAGE_UPLOAD_DIR: Path = UPLOAD_DIR / "images"
    VIDEO_UPLOAD_DIR: Path = UPLOAD_DIR / "videos"
    PRETRAINED_DIR: Path = BASE_DIR / "pretrained"
    
    # Model Settings
    STYLE_TRANSFER_MODEL_URL: str = "https://tfhub.dev/google/magenta/arbitrary-image-stylization-v1-256/2"
    MAX_IMAGE_SIZE: int = 1024
    DEFAULT_STYLE_STRENGTH: float = 1.0
    
    # Processing Settings
    VIDEO_FPS: int = 30
    VIDEO_MAX_DURATION: int = 60  # seconds
    BATCH_SIZE: int = 4
    
    # Device Settings
    DEVICE: str = "cuda"  # Will fallback to CPU if CUDA not available
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Create settings instance
settings = Settings()

# Ensure directories exist
settings.IMAGE_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
settings.VIDEO_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
settings.PRETRAINED_DIR.mkdir(parents=True, exist_ok=True)
