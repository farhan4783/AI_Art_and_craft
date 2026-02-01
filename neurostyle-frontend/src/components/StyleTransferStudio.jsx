import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, Download, Loader, Image as ImageIcon, Sliders } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { styleTransferAPI } from '../utils/api';

function StyleTransferStudio() {
    const [contentImage, setContentImage] = useState(null);
    const [styleImage, setStyleImage] = useState(null);
    const [resultImage, setResultImage] = useState(null);
    const [processing, setProcessing] = useState(false);
    const [styleStrength, setStyleStrength] = useState(1.0);
    const [preserveEdges, setPreserveEdges] = useState(false);
    const [preserveColors, setPreserveColors] = useState(false);

    const onContentDrop = useCallback((acceptedFiles) => {
        const file = acceptedFiles[0];
        setContentImage({
            file,
            preview: URL.createObjectURL(file)
        });
    }, []);

    const onStyleDrop = useCallback((acceptedFiles) => {
        const file = acceptedFiles[0];
        setStyleImage({
            file,
            preview: URL.createObjectURL(file)
        });
    }, []);

    const contentDropzone = useDropzone({
        onDrop: onContentDrop,
        accept: { 'image/*': ['.png', '.jpg', '.jpeg', '.webp'] },
        multiple: false
    });

    const styleDropzone = useDropzone({
        onDrop: onStyleDrop,
        accept: { 'image/*': ['.png', '.jpg', '.jpeg', '.webp'] },
        multiple: false
    });

    const handleTransfer = async () => {
        if (!contentImage || !styleImage) {
            alert('Please upload both content and style images');
            return;
        }

        setProcessing(true);
        try {
            const result = await styleTransferAPI.transferImageStyle(
                contentImage.file,
                styleImage.file,
                {
                    styleStrength,
                    preserveEdges,
                    preserveColors
                }
            );
            setResultImage(result);
        } catch (error) {
            console.error('Style transfer failed:', error);
            alert('Style transfer failed. Please try again.');
        } finally {
            setProcessing(false);
        }
    };

    const handleDownload = () => {
        if (!resultImage) return;

        const link = document.createElement('a');
        link.href = resultImage;
        link.download = 'neurostyle-result.jpg';
        link.click();
    };

    return (
        <div className="studio">
            <div className="container">
                <div className="studio-header">
                    <h1>Style Transfer Studio</h1>
                    <p>Upload your content image and choose an artistic style to transform it</p>
                </div>

                <div className="studio-grid">
                    {/* Content Image Upload */}
                    <div className="upload-section">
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

                    {/* Style Image Upload */}
                    <div className="upload-section">
                        <h3>Style Image</h3>
                        <div {...styleDropzone.getRootProps()} className={`dropzone ${styleDropzone.isDragActive ? 'active' : ''}`}>
                            <input {...styleDropzone.getInputProps()} />
                            {styleImage ? (
                                <img src={styleImage.preview} alt="Style" className="preview-image" />
                            ) : (
                                <div className="dropzone-content">
                                    <ImageIcon size={48} />
                                    <p>Drag & drop style image</p>
                                    <p className="text-muted">or click to browse</p>
                                </div>
                            )}
                        </div>
                    </div>
                </div>

                {/* Controls */}
                <div className="controls-section glass-card">
                    <div className="control-group">
                        <label>
                            <Sliders size={20} />
                            Style Strength: {styleStrength.toFixed(2)}
                        </label>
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

                    <div className="checkbox-group">
                        <label className="checkbox-label">
                            <input
                                type="checkbox"
                                checked={preserveEdges}
                                onChange={(e) => setPreserveEdges(e.target.checked)}
                            />
                            Preserve Edges
                        </label>

                        <label className="checkbox-label">
                            <input
                                type="checkbox"
                                checked={preserveColors}
                                onChange={(e) => setPreserveColors(e.target.checked)}
                            />
                            Preserve Colors
                        </label>
                    </div>

                    <button
                        onClick={handleTransfer}
                        disabled={!contentImage || !styleImage || processing}
                        className="btn btn-primary"
                        style={{ width: '100%' }}
                    >
                        {processing ? (
                            <>
                                <Loader className="spinner" size={20} />
                                Processing...
                            </>
                        ) : (
                            <>
                                <ImageIcon size={20} />
                                Apply Style Transfer
                            </>
                        )}
                    </button>
                </div>

                {/* Result */}
                <AnimatePresence>
                    {resultImage && (
                        <motion.div
                            className="result-section glass-card"
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            exit={{ opacity: 0, y: -20 }}
                        >
                            <h3>Result</h3>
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
        .studio {
          min-height: 100vh;
          padding: var(--spacing-2xl) 0;
        }
        
        .studio-header {
          text-align: center;
          margin-bottom: var(--spacing-2xl);
        }
        
        .studio-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
          gap: var(--spacing-lg);
          margin-bottom: var(--spacing-lg);
        }
        
        .upload-section h3 {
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
        
        .controls-section {
          margin-bottom: var(--spacing-lg);
        }
        
        .control-group {
          margin-bottom: var(--spacing-md);
        }
        
        .control-group label {
          display: flex;
          align-items: center;
          gap: var(--spacing-xs);
          margin-bottom: var(--spacing-sm);
          font-weight: 600;
        }
        
        .checkbox-group {
          display: flex;
          gap: var(--spacing-lg);
          margin-bottom: var(--spacing-md);
        }
        
        .checkbox-label {
          display: flex;
          align-items: center;
          gap: var(--spacing-xs);
          cursor: pointer;
        }
        
        .checkbox-label input[type="checkbox"] {
          width: 20px;
          height: 20px;
          cursor: pointer;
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

export default StyleTransferStudio;
