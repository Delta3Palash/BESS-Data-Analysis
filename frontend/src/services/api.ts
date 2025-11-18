/**
 * API client for BESS Data Analysis backend
 */
import axios, { AxiosInstance, AxiosError } from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

class ApiClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor
    this.client.interceptors.request.use(
      (config) => {
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // Response interceptor
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError) => {
        console.error('API Error:', error.response?.data || error.message);
        return Promise.reject(error);
      }
    );
  }

  // Health check
  async checkHealth() {
    const response = await this.client.get('/health');
    return response.data;
  }

  // Data endpoints
  async queryData(params: {
    start_time?: string;
    end_time?: string;
    limit?: number;
    offset?: number;
  }) {
    const response = await this.client.post('/data/query', params);
    return response.data;
  }

  async getStats() {
    const response = await this.client.get('/data/stats');
    return response.data;
  }

  // Analysis endpoints
  async detectAnomalies(params: {
    analysis_type: string;
    start_time?: string;
    end_time?: string;
  }) {
    const response = await this.client.post('/analysis/detect-anomalies', params);
    return response.data;
  }

  async getCurrentStatus() {
    const response = await this.client.get('/analysis/current-status');
    return response.data;
  }
}

export const apiClient = new ApiClient();
export default apiClient;
