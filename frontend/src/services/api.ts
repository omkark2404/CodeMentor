import axios from 'axios';
import { BACKEND_URL } from '@/utils/constants';

export const api = axios.create({
  baseURL: BACKEND_URL,
  headers: { 'Content-Type': 'application/json' },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers = config.headers ?? {};
    (config.headers as any).Authorization = `Bearer ${token}`;
  }
  return config;
});

export const endpoints = {
  login: '/api/v1/login',
  register: '/api/v1/register',
  analyze: '/api/v1/analyze',
  history: '/api/v1/history',
  metrics: '/api/v1/metrics',
  health: '/api/v1/health',
  modelStatus: '/api/model-status',
};
