import React from 'react';
import { Link } from 'react-router-dom';
import { Palette, Video, Sparkles, Zap, Shield, Cpu } from 'lucide-react';
import { motion } from 'framer-motion';

function Hero() {
    return (
        <div className="hero">
            <div className="container">
                {/* Hero Section */}
                <motion.div
                    className="hero-content"
                    initial={{ opacity: 0, y: 30 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.8 }}
                >
                    <h1 className="hero-title">
                        Transform Your Images into
                        <br />
                        Stunning Artworks
                    </h1>

                    <p className="hero-subtitle">
                        Harness the power of advanced neural networks to apply artistic styles
                        to your photos and videos in real-time. Create masterpieces with AI.
                    </p>

                    <div className="hero-cta">
                        <Link to="/studio" className="btn btn-primary">
                            <Palette size={20} />
                            Start Creating
                        </Link>
                        <Link to="/mixer" className="btn btn-secondary">
                            <Sparkles size={20} />
                            Mix Styles
                        </Link>
                    </div>
                </motion.div>

                {/* Features Grid */}
                <motion.div
                    className="features-grid"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: 0.3, duration: 0.8 }}
                >
                    <FeatureCard
                        icon={<Zap size={32} />}
                        title="Lightning Fast"
                        description="Real-time style transfer powered by optimized neural networks"
                    />
                    <FeatureCard
                        icon={<Palette size={32} />}
                        title="Multiple Styles"
                        description="Choose from Van Gogh, Picasso, Monet, and many more artistic styles"
                    />
                    <FeatureCard
                        icon={<Video size={32} />}
                        title="Video Processing"
                        description="Apply artistic styles to videos with frame-by-frame consistency"
                    />
                    <FeatureCard
                        icon={<Sparkles size={32} />}
                        title="Style Mixing"
                        description="Blend multiple artistic styles to create unique combinations"
                    />
                    <FeatureCard
                        icon={<Cpu size={32} />}
                        title="AI-Powered"
                        description="Advanced deep learning models for high-quality results"
                    />
                    <FeatureCard
                        icon={<Shield size={32} />}
                        title="Privacy First"
                        description="All processing happens locally, your images stay private"
                    />
                </motion.div>

                {/* Example Gallery */}
                <motion.div
                    className="example-section"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: 0.6, duration: 0.8 }}
                >
                    <h2 className="text-center mb-lg">See What's Possible</h2>
                    <p className="text-center mb-xl" style={{ color: 'var(--color-text-secondary)' }}>
                        Transform ordinary photos into extraordinary artworks
                    </p>

                    <div className="example-grid">
                        <ExampleCard
                            title="Van Gogh Style"
                            description="Starry Night impressionism"
                        />
                        <ExampleCard
                            title="Picasso Cubism"
                            description="Abstract geometric art"
                        />
                        <ExampleCard
                            title="Monet Impressionism"
                            description="Water lilies aesthetic"
                        />
                        <ExampleCard
                            title="Cyberpunk Neon"
                            description="Futuristic digital art"
                        />
                    </div>
                </motion.div>
            </div>

            <style jsx>{`
        .hero {
          min-height: 100vh;
          padding: var(--spacing-2xl) 0;
          background: radial-gradient(circle at 50% 0%, rgba(99, 102, 241, 0.1) 0%, transparent 50%);
        }
        
        .hero-content {
          text-align: center;
          max-width: 900px;
          margin: 0 auto var(--spacing-2xl);
        }
        
        .hero-title {
          margin-bottom: var(--spacing-md);
        }
        
        .hero-subtitle {
          font-size: 1.25rem;
          max-width: 700px;
          margin: 0 auto var(--spacing-xl);
        }
        
        .hero-cta {
          display: flex;
          gap: var(--spacing-md);
          justify-content: center;
          flex-wrap: wrap;
        }
        
        .features-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
          gap: var(--spacing-lg);
          margin-bottom: var(--spacing-2xl);
        }
        
        .example-section {
          margin-top: var(--spacing-2xl);
        }
        
        .example-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
          gap: var(--spacing-lg);
        }
      `}</style>
        </div>
    );
}

function FeatureCard({ icon, title, description }) {
    return (
        <motion.div
            className="glass-card feature-card"
            whileHover={{ scale: 1.05 }}
            transition={{ type: "spring", stiffness: 300 }}
        >
            <div className="feature-icon">{icon}</div>
            <h3>{title}</h3>
            <p>{description}</p>

            <style jsx>{`
        .feature-card {
          text-align: center;
        }
        
        .feature-icon {
          display: inline-flex;
          padding: var(--spacing-md);
          background: var(--color-accent-gradient);
          border-radius: var(--radius-md);
          margin-bottom: var(--spacing-md);
          color: white;
        }
      `}</style>
        </motion.div>
    );
}

function ExampleCard({ title, description }) {
    return (
        <motion.div
            className="glass-card example-card"
            whileHover={{ scale: 1.02 }}
        >
            <div className="example-placeholder">
                <Palette size={48} style={{ opacity: 0.3 }} />
            </div>
            <h3>{title}</h3>
            <p>{description}</p>

            <style jsx>{`
        .example-card {
          text-align: center;
        }
        
        .example-placeholder {
          width: 100%;
          aspect-ratio: 16/9;
          background: var(--color-bg-tertiary);
          border-radius: var(--radius-md);
          display: flex;
          align-items: center;
          justify-content: center;
          margin-bottom: var(--spacing-md);
        }
      `}</style>
        </motion.div>
    );
}

export default Hero;
