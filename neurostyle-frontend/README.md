# NeuroStyle Frontend

Premium React application for AI-powered art style transfer.

## Setup

1. Install dependencies:
```bash
npm install
```

2. Start development server:
```bash
npm run dev
```

3. Build for production:
```bash
npm run build
```

## Features

- **Drag & Drop**: Intuitive file upload
- **Real-time Preview**: See results instantly
- **Premium UI**: Glassmorphism design with animations
- **Responsive**: Works on all devices
- **Multiple Pages**:
  - Home: Feature showcase
  - Studio: Image style transfer
  - Video: Video processing
  - Mixer: Multi-style blending

## Technologies

- React 18
- Vite
- Framer Motion
- React Dropzone
- Axios
- Lucide Icons

## Development

The app connects to the backend API at `http://localhost:8000` via proxy configured in `vite.config.js`.

## Pages

- `/` - Hero landing page
- `/studio` - Image style transfer studio
- `/video` - Video processor
- `/mixer` - Style mixer
