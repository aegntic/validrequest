import axios from 'axios';
import { SearchResult } from '../types';

const API_BASE_URL = process.env.REACT_APP_API_URL || '';

// Create axios instance with default config
const api = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests if available
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Search contact
export const searchContact = async (query: string, deepSearch: boolean = false): Promise<SearchResult> => {
  const response = await api.post('/public/search', {
    query,
    deep_search: deepSearch,
  });
  return response.data;
};// Bulk search
export const bulkSearch = async (queries: string[], deepSearch: boolean = false): Promise<SearchResult[]> => {
  const response = await api.post('/bulk-search', {
    queries,
    deep_search: deepSearch,
  });
  return response.data;
};

// Get search results by ID
export const getSearchResults = async (searchId: string): Promise<SearchResult> => {
  const response = await api.get(`/search/${searchId}`);
  return response.data;
};

// Export search results
export const exportSearchResults = async (
  format: 'json' | 'csv' | 'pdf',
  searchIds?: string[]
): Promise<{ data: any; filename: string }> => {
  const params = new URLSearchParams({ format });
  if (searchIds?.length) {
    searchIds.forEach(id => params.append('search_ids', id));
  }
  
  const response = await api.get(`/export/${format}?${params.toString()}`);
  return response.data;
};

// WebSocket connection
export const connectWebSocket = (token: string): WebSocket => {
  const wsUrl = `${API_BASE_URL.replace('http', 'ws')}/api/v1/ws?token=${token}`;
  return new WebSocket(wsUrl);
};