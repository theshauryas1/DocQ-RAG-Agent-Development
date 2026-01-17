/**
 * API client for DocQ backend
 */
import axios from 'axios';

const api = axios.create({
    baseURL: '/api',
    timeout: 120000, // 2 minutes for LLM responses
});

// ==================== Documents API ====================

export const documentsApi = {
    upload: async (file, onProgress) => {
        const formData = new FormData();
        formData.append('file', file);

        const response = await api.post('/documents/upload', formData, {
            headers: { 'Content-Type': 'multipart/form-data' },
            onUploadProgress: (progressEvent) => {
                if (onProgress) {
                    const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total);
                    onProgress(percent);
                }
            }
        });
        return response.data;
    },

    list: async () => {
        const response = await api.get('/documents');
        return response.data;
    },

    delete: async (id) => {
        const response = await api.delete(`/documents/${id}`);
        return response.data;
    },

    getStats: async () => {
        const response = await api.get('/documents/stats');
        return response.data;
    }
};

// ==================== Chat API ====================

export const chatApi = {
    send: async (message, sessionId = null) => {
        const response = await api.post('/chat', {
            message,
            session_id: sessionId
        });
        return response.data;
    },

    getSessions: async () => {
        const response = await api.get('/chat/sessions');
        return response.data;
    },

    createSession: async () => {
        const response = await api.post('/chat/sessions');
        return response.data;
    },

    getSession: async (id) => {
        const response = await api.get(`/chat/sessions/${id}`);
        return response.data;
    },

    deleteSession: async (id) => {
        const response = await api.delete(`/chat/sessions/${id}`);
        return response.data;
    }
};

// ==================== Settings API ====================

export const settingsApi = {
    getLLMSettings: async () => {
        const response = await api.get('/settings/llm');
        return response.data;
    },

    updateLLMSettings: async (provider, apiKey = null) => {
        const response = await api.put('/settings/llm', {
            provider,
            api_key: apiKey
        });
        return response.data;
    },

    getProviders: async () => {
        const response = await api.get('/settings/providers');
        return response.data;
    }
};

export default api;
