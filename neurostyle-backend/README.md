# NeuroStyle Backend

FastAPI server for neural style transfer, video processing, and style mixing.

## Setup

1. Create virtual environment:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Start server:
```bash
python server.py
```

Server runs on `http://localhost:8000`
API docs available at `http://localhost:8000/docs`

## Features

- **Image Style Transfer**: Apply artistic styles to images
- **Video Processing**: Frame-by-frame video stylization
- **Style Mixing**: Blend multiple artistic styles
- **GPU Support**: CUDA acceleration when available

## API Endpoints

- `GET /health` - Health check
- `GET /styles` - List available styles
- `POST /transfer/image` - Image style transfer
- `POST /transfer/video` - Video style transfer
- `POST /mix/styles` - Mix multiple styles

## Configuration

Edit `config.py` to customize settings:
- Image size limits
- Video duration limits
- Device selection (CPU/GPU)
- Upload directories
