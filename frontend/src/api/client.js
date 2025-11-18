import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const api = {
  // Stats
  getStats: () => apiClient.get('/api/stats'),

  // Sync
  syncSource: (source, sourcePath) =>
    apiClient.post('/api/sync', { source, source_path: sourcePath }),

  // Conversations
  search Conversations: (params) =>
    apiClient.post('/api/conversations/search', params),

  getConversation: (id) =>
    apiClient.get(`/api/conversations/${id}`),

  // Messages
  getFullMessage: (id) =>
    apiClient.get(`/api/messages/${id}/full`),

  // Semantic Search
  semanticSearch: (query, limit = 10, source = null) =>
    apiClient.post('/api/search/semantic', { query, limit, source }),

  // Filters
  getProjects: () => apiClient.get('/api/projects'),
  getTags: () => apiClient.get('/api/tags'),
  getSources: () => apiClient.get('/api/sources'),
}

export default apiClient
