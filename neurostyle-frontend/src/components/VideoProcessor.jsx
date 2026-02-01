import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, Download, Loader, Video as VideoIcon, Film } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { styleTransferAPI } from '../utils/api';

function VideoProcessor() {
    const [contentVideo, setContentVideo] = useState(null);
    const [styleImage, setStyleImage] = useState(null);
    const [resultVideo, setResultVideo] = useState(null);
    const [processing, setProcessing] = useState(false);
    const [styleStrength, setStyleStrength] = useState(1.0);
    const [maxDuration, setMaxDuration] = useState(30);

    const onVideoDrop = useCallback((acceptedFiles) => {
        const file = acceptedFiles[0];
        setContentVideo({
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

    const videoDropzone = useDropzone({
        onDrop: onVideoDrop,
        accept: { 'video/*': ['.mp4', '.avi', '.mov', '.mkv'] },
        multiple: false
    });

    const styleDropzone = useDropzone({
        onDrop: onStyleDrop,
        accept: { 'image/*': ['.png', '.jpg', '.jpeg', '.webp'] },
        multiple: false
    });

    const handleProcess = async () => {
        if (!contentVideo || !styleImage) {
            alert('Please upload both video and style image');
            return;
        }

        setProcessing(true);
        try {
            const result = await styleTransferAPI.transferVideoStyle(
                contentVideo.file,
                styleImage.file,
                {
                    styleStrength,
                    maxDuration
                }
            );
            setResultVideo(result);
        } catch (error) {
            console.error('Video processing failed:', error);
            alert('Video processing failed. Please try again.');
        } finally {
            setProcessing(false);
        }
    };

    const handleDownload = () => {
        if (!resultVideo) return;

        const link = document.createElement('a');
        link.href = resultVideo;
        link.download = 'neurostyle-video-result.mp4';
        link.click();
    };

    return (
        <div className="video-processor">
            <div className="container">
                <div className="header">
                    <h1>Video Style Transfer</h1>
                    <p>Transform your videos into artistic masterpieces frame by frame</p>
                </div>

                <div className="upload-grid">
                    {/* Video Upload */}
                    <div className="upload-section">
                        <h3>Content Video</h3>
                        <div {...videoDropzone.getRootProps()} className={`dropzone ${videoDropzone.isDragActive ? 'active' : ''}`}>
                            <input {...videoDropzone.getInputProps()} />
                            {contentVideo ? (
                                <video src={contentVideo.preview} controls className="preview-video" />
                            ) : (
                                <div className="dropzone-content">
                                    <VideoIcon size={48} />
                                    <p>Drag & drop your video here</p>
                                    <p className="text-muted">Max duration: {maxDuration}s</p>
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
                                    <Film size={48} />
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
                        <label>Style Strength: {styleStrength.toFixed(2)}</label>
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

                    <div className="control-group">
                        <label>Max Duration: {maxDuration}s</label>
                        <input
                            type="range"
                            min="5"
                            max="60"
                            step="5"
                            value={maxDuration}
                            onChange={(e) => setMaxDuration(parseInt(e.target.value))}
                            className="slider"
                        />
                    </div>

                    <button
                        onClick={handleProcess}
                        disabled={!contentVideo || !styleImage || processing}
                        className="btn btn-primary"
                        style={{ width: '100%' }}
                    >
                        {processing ? (
                            <>
                                <Loader className="spinner" size={20} />
                                Processing Video... (This may take a while)
                            </>
                        ) : (
                            <>
                                <VideoIcon size={20} />
                                Process Video
                            </>
                        )}
                    </button>
                </div>

                {/* Result */}
                <AnimatePresence>
                    {resultVideo && (
                        <motion.div
                            className="result-section glass-card"
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            exit={{ opacity: 0, y: -20 }}
                        >
                            <h3>Stylized Video</h3>
                            <video src={resultVideo} controls className="result-video" />
                            <button onClick={handleDownload} className="btn btn-primary">
                                <Download size={20} />
                                Download Video
                            </button>
                        </motion.div>
                    )}
                </AnimatePresence>
            </div>

            <style jsx>{`
        .video-processor {
          min-height: 100vh;
          padding: var(--spacing-2xl) 0;
        }
        
        .header {
          text-align: center;
          margin-bottom: var(--spacing-2xl);
        }
        
        .upload-grid {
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
        
        .preview-video,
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
          display: block;
          margin-bottom: var(--spacing-sm);
          font-weight: 600;
        }
        
        .result-section {
          text-align: center;
        }
        
        .result-video {
          width: 100%;
          max-width: 800px;
          border-radius: var(--radius-lg);
          margin: var(--spacing-lg) 0;
        }
      `}</style>
        </div>
    );
}

export default VideoProcessor;
