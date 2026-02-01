import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import { Palette, Video, Sparkles, Home } from 'lucide-react';
import Hero from './components/Hero';
import StyleTransferStudio from './components/StyleTransferStudio';
import VideoProcessor from './components/VideoProcessor';
import StyleMixer from './components/StyleMixer';
import './index.css';

function App() {
  return (
    <Router>
      <div className="app">
        <Navbar />
        <Routes>
          <Route path="/" element={<Hero />} />
          <Route path="/studio" element={<StyleTransferStudio />} />
          <Route path="/video" element={<VideoProcessor />} />
          <Route path="/mixer" element={<StyleMixer />} />
        </Routes>
      </div>
    </Router>
  );
}

function Navbar() {
  return (
    <nav className="navbar">
      <div className="container">
        <div className="nav-content">
          <Link to="/" className="logo">
            <Palette size={32} />
            <span>NeuroStyle</span>
          </Link>

          <div className="nav-links">
            <Link to="/" className="nav-link">
              <Home size={20} />
              <span>Home</span>
            </Link>
            <Link to="/studio" className="nav-link">
              <Palette size={20} />
              <span>Studio</span>
            </Link>
            <Link to="/video" className="nav-link">
              <Video size={20} />
              <span>Video</span>
            </Link>
            <Link to="/mixer" className="nav-link">
              <Sparkles size={20} />
              <span>Mixer</span>
            </Link>
          </div>
        </div>
      </div>

      <style jsx>{`
        .navbar {
          position: sticky;
          top: 0;
          z-index: 100;
          background: var(--color-bg-glass);
          backdrop-filter: blur(20px);
          border-bottom: 1px solid var(--color-border);
          padding: var(--spacing-sm) 0;
        }
        
        .nav-content {
          display: flex;
          align-items: center;
          justify-content: space-between;
        }
        
        .logo {
          display: flex;
          align-items: center;
          gap: var(--spacing-sm);
          font-family: var(--font-display);
          font-size: 1.5rem;
          font-weight: 800;
          text-decoration: none;
          color: var(--color-text-primary);
          transition: all var(--transition-base);
        }
        
        .logo:hover {
          color: var(--color-accent-primary);
          transform: scale(1.05);
        }
        
        .nav-links {
          display: flex;
          gap: var(--spacing-sm);
        }
        
        .nav-link {
          display: flex;
          align-items: center;
          gap: var(--spacing-xs);
          padding: var(--spacing-xs) var(--spacing-md);
          border-radius: var(--radius-md);
          text-decoration: none;
          color: var(--color-text-secondary);
          font-weight: 500;
          transition: all var(--transition-base);
        }
        
        .nav-link:hover {
          color: var(--color-text-primary);
          background: var(--color-bg-tertiary);
        }
        
        @media (max-width: 768px) {
          .nav-link span {
            display: none;
          }
        }
      `}</style>
    </nav>
  );
}

export default App;
