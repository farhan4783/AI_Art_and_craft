# NeuroStyle - AI-Powered Art Style Transfer Platform

Transform your images and videos into stunning artworks using advanced neural style transfer powered by deep learning.

![NeuroStyle](https://img.shields.io/badge/AI-Neural%20Style%20Transfer-blueviolet)
![Python](https://img.shields.io/badge/Python-3.9+-blue)
![React](https://img.shields.io/badge/React-18.2-61dafb)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688)

## 🎨 Features

### Core Capabilities
- **Image Style Transfer**: Apply artistic styles from famous painters (Van Gogh, Picasso, Monet, etc.)
- **Video Style Transfer**: Transform videos frame-by-frame with consistent styling
- **Style Mixing**: Blend multiple artistic styles with adjustable weights
- **Real-time Processing**: Optimized neural networks for fast inference
- **Edge & Color Preservation**: Advanced options to maintain image characteristics

### Technical Highlights
- **Multi-Model AI Pipeline**: TensorFlow Hub + PyTorch implementations
- **GPU Acceleration**: CUDA support for faster processing
- **Premium UI**: Glassmorphism design with smooth animations
- **Drag & Drop**: Intuitive file upload interface
- **Responsive Design**: Works on desktop and mobile devices

## 🚀 Quick Start

### Prerequisites
- Python 3.9 or higher
- Node.js 16 or higher
- (Optional) CUDA-capable GPU for faster processing

### Backend Setup

```bash
# Navigate to backend directory
cd neurostyle-backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the server
python server.py
```

The backend API will be available at `http://localhost:8000`
API documentation: `http://localhost:8000/docs`

### Frontend Setup

```bash
# Navigate to frontend directory
cd neurostyle-frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at `http://localhost:5173`

## 📖 Usage

### Image Style Transfer

1. Navigate to the **Studio** page
2. Upload your content image (the photo you want to stylize)
3. Upload a style image (artwork whose style you want to apply)
4. Adjust style strength and preservation options
5. Click "Apply Style Transfer"
6. Download your stylized result

### Video Processing

1. Navigate to the **Video** page
2. Upload your video file (max 60 seconds recommended)
3. Upload a style image
4. Adjust style strength and max duration
5. Click "Process Video" (this may take several minutes)
6. Download your stylized video

### Style Mixing

1. Navigate to the **Mixer** page
2. Upload your content image
3. Add 2 or more style images
4. Adjust the weight for each style
5. Click "Normalize Weights" to balance them
6. Click "Mix Styles"
7. Download your unique mixed result

## 🏗️ Project Structure

```
neurostyle/
├── backend/
│   ├── server.py              # FastAPI application
│   ├── config.py              # Configuration settings
│   ├── requirements.txt       # Python dependencies
│   ├── models/
│   │   ├── style_transfer.py  # Neural style transfer model
│   │   ├── video_processor.py # Video processing pipeline
│   │   └── style_mixer.py     # Multi-style blending
│   └── utils/
│       └── image_utils.py     # Image processing utilities
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx            # Main application
│   │   ├── components/
│   │   │   ├── Hero.jsx       # Landing page
│   │   │   ├── StyleTransferStudio.jsx
│   │   │   ├── VideoProcessor.jsx
│   │   │   └── StyleMixer.jsx
│   │   ├── utils/
│   │   │   └── api.js         # API client
│   │   └── index.css          # Design system
│   ├── package.json
│   └── vite.config.js
│
└── README.md
```

![alt text](image.png)


## 🎯 API Endpoints

### Image Style Transfer
```http
POST /transfer/image
Content-Type: multipart/form-data

Parameters:
- content_image: File
- style_image: File
- style_strength: float (0-1)
- preserve_edges: boolean
- preserve_colors: boolean
```

### Video Style Transfer
```http
POST /transfer/video
Content-Type: multipart/form-data

Parameters:
- content_video: File
- style_image: File
- style_strength: float (0-1)
- max_duration: int (seconds)
```

### Style Mixing
```http
POST /mix/styles
Content-Type: multipart/form-data

Parameters:
- content_image: File
- style_images: File[] (multiple)
- weights: JSON array of floats
- style_strength: float (0-1)
```

## 🧠 How It Works

NeuroStyle uses **neural style transfer**, a deep learning technique that separates and recombines content and style from different images:

1. **Content Extraction**: A pre-trained CNN (VGG19) extracts content features from your image
2. **Style Extraction**: The same network extracts style features (textures, colors, patterns) from the artistic reference
3. **Style Transfer**: The model combines content and style features to generate a new image
4. **Optimization**: Iterative refinement produces the final stylized result

For videos, this process is applied frame-by-frame with temporal consistency checks.

## 🎨 Available Styles

- **Impressionism**: Van Gogh (Starry Night), Monet (Water Lilies)
- **Post-Impressionism**: Cézanne, Renoir
- **Cubism**: Picasso
- **Abstract**: Kandinsky, Pollock
- **Japanese Art**: Hokusai (The Great Wave)
- **Expressionism**: Edvard Munch (The Scream)
- **Art Nouveau**: Gustav Klimt
- **Modern**: Pop Art, Cyberpunk, Watercolor

## ⚙️ Configuration

Edit `backend/config.py` to customize:

- `MAX_IMAGE_SIZE`: Maximum image dimension (default: 1024px)
- `VIDEO_MAX_DURATION`: Maximum video length (default: 60s)
- `DEVICE`: Processing device ('cuda' or 'cpu')
- `CORS_ORIGINS`: Allowed frontend origins

## 🚀 Performance Tips

- **GPU Acceleration**: Install CUDA and cuDNN for 10-20x faster processing
- **Image Size**: Smaller images process faster (resize to 512-1024px)
- **Video Duration**: Keep videos under 30 seconds for reasonable processing time
- **Batch Processing**: Process multiple images sequentially rather than simultaneously

## 🛠️ Technologies Used

### Backend
- **FastAPI**: Modern async web framework
- **PyTorch**: Deep learning framework
- **TensorFlow Hub**: Pre-trained models
- **OpenCV**: Video processing
- **Pillow**: Image manipulation

### Frontend
- **React 18**: UI framework
- **Vite**: Build tool
- **Framer Motion**: Animations
- **React Dropzone**: File uploads
- **Axios**: HTTP client
- **Lucide React**: Icons

## 📝 License

This project is for educational and research purposes.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

## 🙏 Acknowledgments

- Neural style transfer algorithm based on [Gatys et al. (2015)](https://arxiv.org/abs/1508.06576)
- Pre-trained models from TensorFlow Hub
- Artistic style references from public domain artworks

## 📧 Contact

For questions or feedback, please open an issue on GitHub.

---

**Made by Farhan**
