import axios from 'axios';
import type {
  BESSData,
  WarningData,
  HealthStatus,
  DetailedHealthStatus,
  DataStats,
  WarningAnalysis,
  DailyWarnings,
  AnomalyResult,
} from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`[API] ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('[API Error]', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

// Health endpoints
export const healthApi = {
  getHealth: () => api.get<HealthStatus>('/health'),
  getDetailedHealth: () => api.get<DetailedHealthStatus>('/health/detailed'),
  getReadiness: () => api.get('/health/ready'),
  getLiveness: () => api.get('/health/live'),
};

// Data endpoints
export const dataApi = {
  getBESSData: (params?: {
    skip?: number;
    limit?: number;
    start_date?: string;
    end_date?: string;
    min_soc?: number;
    max_soc?: number;
  }) => api.get<BESSData[]>('/data/bess', { params }),

  getWarningData: (params?: {
    skip?: number;
    limit?: number;
    start_date?: string;
    end_date?: string;
    warnings_only?: boolean;
  }) => api.get<WarningData[]>('/data/warnings', { params }),

  getBESSStats: () => api.get<DataStats>('/data/bess/stats'),
  getWarningStats: () => api.get<DataStats>('/data/warnings/stats'),
};

// Analysis endpoints
export const analysisApi = {
  detectFlatSOC: (params?: {
    current_threshold?: number;
    soc_change_threshold?: number;
  }) => api.get<AnomalyResult[]>('/analysis/flat-soc', { params }),

  analyzeWarningsBySOC: () =>
    api.get<WarningAnalysis[]>('/analysis/warnings-by-soc'),

  analyzeWarningsByDay: (params?: {
    start_date?: string;
    end_date?: string;
  }) => api.get<DailyWarnings[]>('/analysis/warnings-by-day', { params }),

  analyzeVoltageDeviation: (params?: {
    soc_threshold?: number;
    deviation_threshold?: number;
  }) => api.get('/analysis/voltage-deviation', { params }),
};

export default api;
