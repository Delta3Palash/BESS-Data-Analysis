/**
 * Tests for data fetching hooks
 */
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useDataQuery, useStats, useCurrentStatus } from '@/hooks/useData';
import { apiClient } from '@/services/api';
import React from 'react';

// Mock the API client
vi.mock('@/services/api', () => ({
  apiClient: {
    queryData: vi.fn(),
    getStats: vi.fn(),
    getCurrentStatus: vi.fn(),
  },
}));

describe('Data Fetching Hooks', () => {
  let queryClient: QueryClient;

  beforeEach(() => {
    queryClient = new QueryClient({
      defaultOptions: {
        queries: {
          retry: false,
        },
      },
    });
    vi.clearAllMocks();
  });

  const wrapper = ({ children }: { children: React.ReactNode }) => (
    <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
  );

  describe('useDataQuery', () => {
    it('fetches data successfully', async () => {
      const mockData = {
        total_count: 10,
        returned_count: 10,
        data: [
          { id: 1, timestamp: '2024-01-01T12:00:00', soc: 50, bmu_total_current: 100 },
        ],
      };

      vi.mocked(apiClient.queryData).mockResolvedValueOnce(mockData);

      const { result } = renderHook(
        () => useDataQuery({ limit: 10, offset: 0 }),
        { wrapper }
      );

      await waitFor(() => expect(result.current.isSuccess).toBe(true));

      expect(result.current.data).toEqual(mockData);
      expect(apiClient.queryData).toHaveBeenCalledWith({ limit: 10, offset: 0 });
    });

    it('handles loading state', () => {
      vi.mocked(apiClient.queryData).mockImplementation(
        () => new Promise(() => {}) // Never resolves
      );

      const { result } = renderHook(
        () => useDataQuery({ limit: 10, offset: 0 }),
        { wrapper }
      );

      expect(result.current.isLoading).toBe(true);
      expect(result.current.data).toBeUndefined();
    });

    it('handles error state', async () => {
      const error = new Error('Failed to fetch data');
      vi.mocked(apiClient.queryData).mockRejectedValueOnce(error);

      const { result } = renderHook(
        () => useDataQuery({ limit: 10, offset: 0 }),
        { wrapper }
      );

      await waitFor(() => expect(result.current.isError).toBe(true));

      expect(result.current.error).toBeTruthy();
    });
  });

  describe('useStats', () => {
    it('fetches stats successfully', async () => {
      const mockStats = {
        total_records: 1000,
        date_range: { start: '2024-01-01', end: '2024-01-31' },
        averages: { soc: 50, bmu_total_current: 100 },
      };

      vi.mocked(apiClient.getStats).mockResolvedValueOnce(mockStats);

      const { result } = renderHook(() => useStats(), { wrapper });

      await waitFor(() => expect(result.current.isSuccess).toBe(true));

      expect(result.current.data).toEqual(mockStats);
      expect(apiClient.getStats).toHaveBeenCalled();
    });

    it('handles loading state', () => {
      vi.mocked(apiClient.getStats).mockImplementation(
        () => new Promise(() => {})
      );

      const { result } = renderHook(() => useStats(), { wrapper });

      expect(result.current.isLoading).toBe(true);
    });
  });

  describe('useCurrentStatus', () => {
    it('fetches current status successfully', async () => {
      const mockStatus = {
        status: 'normal',
        timestamp: '2024-01-01T12:00:00',
        metrics: { soc: 50, bmu_total_current: 100, temperature: 22 },
        warnings: [],
      };

      vi.mocked(apiClient.getCurrentStatus).mockResolvedValueOnce(mockStatus);

      const { result } = renderHook(() => useCurrentStatus(), { wrapper });

      await waitFor(() => expect(result.current.isSuccess).toBe(true));

      expect(result.current.data).toEqual(mockStatus);
      expect(apiClient.getCurrentStatus).toHaveBeenCalled();
    });

    it('handles warning status', async () => {
      const mockStatus = {
        status: 'warning',
        timestamp: '2024-01-01T12:00:00',
        metrics: { soc: 5, bmu_total_current: 100, temperature: 22 },
        warnings: ['Low SOC'],
      };

      vi.mocked(apiClient.getCurrentStatus).mockResolvedValueOnce(mockStatus);

      const { result } = renderHook(() => useCurrentStatus(), { wrapper });

      await waitFor(() => expect(result.current.isSuccess).toBe(true));

      expect(result.current.data?.status).toBe('warning');
      expect(result.current.data?.warnings).toContain('Low SOC');
    });
  });
});
