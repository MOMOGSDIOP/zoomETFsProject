import axios from 'axios';

export function normalizeApiBaseUrl(value = process.env.REACT_APP_API_URL) {
  const baseUrl = value?.trim() || '/api/';
  return baseUrl.endsWith('/') ? baseUrl : `${baseUrl}/`;
}

const api = axios.create({
  baseURL: normalizeApiBaseUrl(),
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default api;
