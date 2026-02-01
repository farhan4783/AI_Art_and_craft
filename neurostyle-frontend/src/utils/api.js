import axios from 'axios';

const API_BASE_URL = '/api';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'multipart/form-data',
    },
});

export const styleTransferAPI = {
    // Transfer style to image
    transferImageStyle: async (contentImage, styleImage, options = {}) => {
        const formData = new FormData();
        formData.append('content_image', contentImage);
        formData.append('style_image', styleImage);
        formData.append('style_strength', options.styleStrength || 1.0);
        formData.append('preserve_edges', options.preserveEdges || false);
        formData.append('preserve_colors', options.preserveColors || false);

        const response = await api.post('/transfer/image', formData, {
            responseType: 'blob',
        });

        return URL.createObjectURL(response.data);
    },

    // Transfer style to video
    transferVideoStyle: async (contentVideo, styleImage, options = {}) => {
        const formData = new FormData();
        formData.append('content_video', contentVideo);
        formData.append('style_image', styleImage);
        formData.append('style_strength', options.styleStrength || 1.0);
        formData.append('max_duration', options.maxDuration || 60);

        const response = await api.post('/transfer/video', formData, {
            responseType: 'blob',
        });

        return URL.createObjectURL(response.data);
    },

    // Mix multiple styles
    mixStyles: async (contentImage, styleImages, weights, styleStrength = 1.0) => {
        const formData = new FormData();
        formData.append('content_image', contentImage);

        styleImages.forEach((styleImage) => {
            formData.append('style_images', styleImage);
        });

        formData.append('weights', JSON.stringify(weights));
        formData.append('style_strength', styleStrength);

        const response = await api.post('/mix/styles', formData, {
            responseType: 'blob',
        });

        return URL.createObjectURL(response.data);
    },

    // Get available styles
    getStyles: async () => {
        const response = await api.get('/styles');
        return response.data.styles;
    },

    // Health check
    healthCheck: async () => {
        const response = await api.get('/health');
        return response.data;
    },
};

export default api;
