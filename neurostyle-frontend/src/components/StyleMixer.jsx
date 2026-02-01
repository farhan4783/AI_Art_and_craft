import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, Download, Loader, Sparkles, Plus, X } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { styleTransferAPI } from '../utils/api';

function StyleMixer() {
    const [contentImage, setContentImage] = useState(null);
    const [styleImages, setStyleImages] = useState([]);
    const [weights, setWeights] = useState([]);
    const [resultImage, setResultImage] = useState(null);
    const [processing, setProcessing] = useState(false);
    const [styleStrength, setStyleStrength] = useState(1.0);

    const onContentDrop = useCallback((acceptedFiles) => {
        const file = acceptedFiles[0];
        setContentImage({
            file,
            preview: URL.createObjectURL(file)
        });
    }, []);

    const contentDropzone = useDropzone({
        onDrop: onContentDrop,
        accept: { 'image/*': ['.png', '.jpg', '.jpeg', '.webp'] },
        multiple: false
    });

    const addStyleImage = (file) => {
        const newStyle = {
            file,
            preview: URL.createObjectURL(file),
            id: Date.now()
        };
        setStyleImages([...styleImages, newStyle]);
        setWeights([...weights, 1.0 / (styleImages.length + 1)]);
    };

    const removeStyleImage = (id) => {
        const newStyles = styleImages.filter(s => s.id !== id);
        setStyleImages(newStyles);

        if (newStyles.length > 0) {
            const equalWeight = 1.0 / newStyles.length;
            setWeights(newStyles.map(() => equalWeight));
        } else {
            setWeights([]);
        }
    };

    const updateWeight = (index, value) => {
        const newWeights = [...weights];
        newWeights[index] = parseFloat(value);
        setWeights(newWeights);
    };

    const normalizeWeights = () => {
        const total = weights.reduce((sum, w) => sum + w, 0);
        if (total > 0) {
            setWeights(weights.map(w => w / total));
        }
    };

    const handleMix = async () => {
        if (!contentImage || styleImages.length < 2) {
            alert('Please upload content image and at least 2 style images');
            return;
        }

        normalizeWeights();
        setProcessing(true);

        try {
            const result = await styleTransferAPI.mixStyles(
                contentImage.file,
                styleImages.map(s => s.file),
                weights,
                styleStrength
            );
            setResultImage(result);
        } catch (error) {
            console.error('Style mixing failed:', error);
            alert('Style mixing failed. Please try again.');
        } finally {
            setProcessing(false);
        }
    };

    const handleDownload = () => {
        if (!resultImage) return;

        const link = document.createElement('a');
        link.href = resultImage;
        link.download = 'neurostyle-mixed-result.jpg';
        link.click();
    };

    return (
        <div className="style-mixer">
            <div className="container">
                <div className="header">
                    <h1>Style Mixer</h1>
                    <p>Blend multiple artistic styles to create unique combinations</p>
                </div>

                {/* Content Image */}
                <div className="content-section">
                    <h3>Content Image</h3>
                    <div {...contentDropzone.getRootProps()} className={`dropzone ${contentDropzone.isDragActive ? 'active' : ''}`}>
                        <input {...contentDropzone.getInputProps()} />
                        {contentImage ? (
                            <img src={contentImage.preview} alt="Content" className="preview-image" />
                        ) : (
                            <div className="dropzone-content">
                                <Upload size={48} />
                                <p>Drag & drop your image here</p>
                                <p className="text-muted">or click to browse</p>
                            </div>
                        )}
                    </div>
                </div>

                {/* Style Images */}
                <div className="styles-section">
                    <div className="styles-header">
                        <h3>Style Images ({styleImages.length})</h3>
                        <label className="btn btn-secondary" style={{ cursor: 'pointer' }}>
                            <Plus size={20} />
                            Add Style
                            <input
                                type="file"
                                accept="image/*"
                                onChange={(e) => {
                                    if (e.target.files[0]) {
                                        addStyleImage(e.target.files[0]);
                                    }
                                }}
                                style={{ display: 'none' }}
                            />
                        </label>
                    </div>

                    <div className="styles-grid">
                        {styleImages.map((style, index) => (
                            <StyleCard
                                key={style.id}
                                style={style}
                                weight={weights[index] || 0}
                                onWeightChange={(value) => updateWeight(index, value)}
                                onRemove={() => removeStyleImage(style.id)}
                            />
                        ))}
                    </div>
                </div>

                {/* Controls */}
                {styleImages.length >= 2 && (
                    <div className="controls-section glass-card">
                        <div className="control-group">
                            <label>Overall Style Strength: {styleStrength.toFixed(2)}</label>
                            <input
                                type="range"
                                min="0"
                                max="1"
                                step="0.1"
                                value={styleStrength}
                                onChange={(e) => setStyleStrength(parseFloat(e.target.value))}
                                className="slider"
                            />
                        </div>

                        <button
                            onClick={normalizeWeights}
                            className="btn btn-secondary"
                            style={{ marginBottom: 'var(--spacing-md)' }}
                        >
                            Normalize Weights
                        </button>

                        <button
                            onClick={handleMix}
                            disabled={!contentImage || styleImages.length < 2 || processing}
                            className="btn btn-primary"
                            style={{ width: '100%' }}
                        >
                            {processing ? (
                                <>
                                    <Loader className="spinner" size={20} />
                                    Mixing Styles...
                                </>
                            ) : (
                                <>
                                    <Sparkles size={20} />
                                    Mix Styles
                                </>
                            )}
                        </button>
                    </div>
                )}

                {/* Result */}
                <AnimatePresence>
                    {resultImage && (
                        <motion.div
                            className="result-section glass-card"
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            exit={{ opacity: 0, y: -20 }}
                        >
                            <h3>Mixed Result</h3>
                            <img src={resultImage} alt="Result" className="result-image" />
                            <button onClick={handleDownload} className="btn btn-primary">
                                <Download size={20} />
                                Download Result
                            </button>
                        </motion.div>
                    )}
                </AnimatePresence>
            </div>

            <style jsx>{`
        .style-mixer {
          min-height: 100vh;
          padding: var(--spacing-2xl) 0;
        }
        
        .header {
          text-align: center;
          margin-bottom: var(--spacing-2xl);
        }
        
        .content-section {
          margin-bottom: var(--spacing-2xl);
        }
        
        .content-section h3 {
          margin-bottom: var(--spacing-md);
        }
        
        .dropzone-content {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: var(--spacing-sm);
          color: var(--color-text-secondary);
        }
        
        .text-muted {
          color: var(--color-text-muted);
          font-size: 0.875rem;
        }
        
        .preview-image {
          width: 100%;
          height: 100%;
          object-fit: cover;
          border-radius: var(--radius-md);
        }
        
        .styles-section {
          margin-bottom: var(--spacing-lg);
        }
        
        .styles-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: var(--spacing-md);
        }
        
        .styles-grid {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
          gap: var(--spacing-md);
        }
        
        .controls-section {
          margin-bottom: var(--spacing-lg);
        }
        
        .control-group {
          margin-bottom: var(--spacing-md);
        }
        
        .control-group label {
          display: block;
          margin-bottom: var(--spacing-sm);
          font-weight: 600;
        }
        
        .result-section {
          text-align: center;
        }
        
        .result-image {
          width: 100%;
          max-width: 800px;
          border-radius: var(--radius-lg);
          margin: var(--spacing-lg) 0;
        }
      `}</style>
        </div>
    );
}

function StyleCard({ style, weight, onWeightChange, onRemove }) {
    return (
        <motion.div
            className="glass-card style-card"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.9 }}
        >
            <button onClick={onRemove} className="remove-btn">
                <X size={16} />
            </button>

            <img src={style.preview} alt="Style" className="style-preview" />

            <div className="weight-control">
                <label>Weight: {weight.toFixed(2)}</label>
                <input
                    type="range"
                    min="0"
                    max="2"
                    step="0.1"
                    value={weight}
                    onChange={(e) => onWeightChange(e.target.value)}
                    className="slider"
                />
            </div>

            <style jsx>{`
        .style-card {
          position: relative;
          padding: var(--spacing-sm);
        }
        
        .remove-btn {
          position: absolute;
          top: var(--spacing-sm);
          right: var(--spacing-sm);
          background: var(--color-error);
          color: white;
          border: none;
          border-radius: 50%;
          width: 28px;
          height: 28px;
          display: flex;
          align-items: center;
          justify-content: center;
          cursor: pointer;
          z-index: 10;
          transition: all var(--transition-base);
        }
        
        .remove-btn:hover {
          transform: scale(1.1);
        }
        
        .style-preview {
          width: 100%;
          aspect-ratio: 1;
          object-fit: cover;
          border-radius: var(--radius-md);
          margin-bottom: var(--spacing-sm);
        }
        
        .weight-control label {
          display: block;
          font-size: 0.875rem;
          margin-bottom: var(--spacing-xs);
          font-weight: 600;
        }
      `}</style>
        </motion.div>
    );
}

export default StyleMixer;
