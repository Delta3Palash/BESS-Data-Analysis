import { describe, it, expect, vi, beforeEach } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useBESSData, useWarningData, useBESSStats, useWarningStats } from '../src/hooks/useData';
import * as api from '../src/services/api';

// Create wrapper with QueryClient
const createWrapper = () => {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
      },
    },
  });

  return ({ children }: { children: React.ReactNode }) => (
    <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
  );
};

describe('Data Fetching Hooks', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('useBESSData', () => {
    it('fetches BESS data successfully', async () => {
      const mockData = [
        {
          id: 1,
          timestamp: '2023-12-01T00:00:00Z',
          bmu1_total_current: 100,
          soc: 50,
          sbmu5_current: 80,
          sbmu7_current: 75,
          sbmu11_current: 70,
          sbmu12_current: 65,
        },
      ];

      vi.spyOn(api.dataApi, 'getBESSData').mockResolvedValue({
        data: mockData,
      } as any);

      const { result } = renderHook(() => useBESSData(), {
        wrapper: createWrapper(),
      });

      // Initially loading
      expect(result.current.isLoading).toBe(true);

      // Wait for data to load
      await waitFor(() => {
        expect(result.current.isLoading).toBe(false);
      });

      expect(result.current.data).toEqual(mockData);
      expect(result.current.error).toBeNull();
    });

    it('handles BESS data fetch error', async () => {
      const error = new Error('Failed to fetch');
      vi.spyOn(api.dataApi, 'getBESSData').mockRejectedValue(error);

      const { result } = renderHook(() => useBESSData(), {
        wrapper: createWrapper(),
      });

      await waitFor(() => {
        expect(result.current.isLoading).toBe(false);
      });

      expect(result.current.error).toBeTruthy();
      expect(result.current.data).toBeUndefined();
    });

    it('passes parameters correctly to API', async () => {
      const params = {
        skip: 10,
        limit: 50,
        min_soc: 20,
        max_soc: 80,
      };

      vi.spyOn(api.dataApi, 'getBESSData').mockResolvedValue({
        data: [],
      } as any);

      renderHook(() => useBESSData(params), {
        wrapper: createWrapper(),
      });

      await waitFor(() => {
        expect(api.dataApi.getBESSData).toHaveBeenCalledWith(params);
      });
    });
  });

  describe('useWarningData', () => {
    it('fetches warning data successfully', async () => {
      const mockData = [
        {
          id: 1,
          timestamp: '2023-12-01T00:00:00Z',
          soc: 50,
          voltage_deviation: 60,
          warning_triggered: 1,
          rack_current: 100,
          rack_avg_temp: 25,
        },
      ];

      vi.spyOn(api.dataApi, 'getWarningData').mockResolvedValue({
        data: mockData,
      } as any);

      const { result } = renderHook(() => useWarningData(), {
        wrapper: createWrapper(),
      });

      await waitFor(() => {
        expect(result.current.isLoading).toBe(false);
      });

      expect(result.current.data).toEqual(mockData);
    });

    it('filters warnings correctly', async () => {
      const params = { warnings_only: true };

      vi.spyOn(api.dataApi, 'getWarningData').mockResolvedValue({
        data: [],
      } as any);

      renderHook(() => useWarningData(params), {
        wrapper: createWrapper(),
      });

      await waitFor(() => {
        expect(api.dataApi.getWarningData).toHaveBeenCalledWith(params);
      });
    });

    it('handles warning data fetch error', async () => {
      vi.spyOn(api.dataApi, 'getWarningData').mockRejectedValue(
        new Error('Network error')
      );

      const { result } = renderHook(() => useWarningData(), {
        wrapper: createWrapper(),
      });

      await waitFor(() => {
        expect(result.current.error).toBeTruthy();
      });
    });
  });

  describe('useBESSStats', () => {
    it('fetches BESS statistics successfully', async () => {
      const mockStats = {
        total_records: 1000,
        date_range: {
          min: '2023-12-01T00:00:00Z',
          max: '2023-12-31T23:59:59Z',
        },
        soc_range: {
          min: 10,
          max: 90,
        },
      };

      vi.spyOn(api.dataApi, 'getBESSStats').mockResolvedValue({
        data: mockStats,
      } as any);

      const { result } = renderHook(() => useBESSStats(), {
        wrapper: createWrapper(),
      });

      await waitFor(() => {
        expect(result.current.isLoading).toBe(false);
      });

      expect(result.current.data).toEqual(mockStats);
    });

    it('handles empty statistics', async () => {
      const emptyStats = {
        total_records: 0,
        date_range: { min: null, max: null },
        soc_range: { min: null, max: null },
      };

      vi.spyOn(api.dataApi, 'getBESSStats').mockResolvedValue({
        data: emptyStats,
      } as any);

      const { result } = renderHook(() => useBESSStats(), {
        wrapper: createWrapper(),
      });

      await waitFor(() => {
        expect(result.current.data).toEqual(emptyStats);
      });
    });
  });

  describe('useWarningStats', () => {
    it('fetches warning statistics successfully', async () => {
      const mockStats = {
        total_records: 500,
        date_range: {
          min: '2023-12-01T00:00:00Z',
          max: '2023-12-31T23:59:59Z',
        },
        soc_range: {
          total_warnings: 100,
          warning_rate: 20,
        },
      };

      vi.spyOn(api.dataApi, 'getWarningStats').mockResolvedValue({
        data: mockStats,
      } as any);

      const { result } = renderHook(() => useWarningStats(), {
        wrapper: createWrapper(),
      });

      await waitFor(() => {
        expect(result.current.data).toEqual(mockStats);
      });
    });
  });

  describe('Loading States', () => {
    it('manages loading state correctly for BESS data', async () => {
      vi.spyOn(api.dataApi, 'getBESSData').mockImplementation(
        () =>
          new Promise((resolve) => {
            setTimeout(() => resolve({ data: [] } as any), 100);
          })
      );

      const { result } = renderHook(() => useBESSData(), {
        wrapper: createWrapper(),
      });

      // Should be loading initially
      expect(result.current.isLoading).toBe(true);
      expect(result.current.data).toBeUndefined();

      // Wait for loading to complete
      await waitFor(
        () => {
          expect(result.current.isLoading).toBe(false);
        },
        { timeout: 3000 }
      );

      expect(result.current.data).toEqual([]);
    });

    it('manages loading state correctly for warning data', async () => {
      vi.spyOn(api.dataApi, 'getWarningData').mockImplementation(
        () =>
          new Promise((resolve) => {
            setTimeout(() => resolve({ data: [] } as any), 100);
          })
      );

      const { result } = renderHook(() => useWarningData(), {
        wrapper: createWrapper(),
      });

      expect(result.current.isLoading).toBe(true);

      await waitFor(
        () => {
          expect(result.current.isLoading).toBe(false);
        },
        { timeout: 3000 }
      );
    });
  });

  describe('Error States', () => {
    it('handles network timeout for BESS data', async () => {
      vi.spyOn(api.dataApi, 'getBESSData').mockRejectedValue(
        new Error('Request timeout')
      );

      const { result } = renderHook(() => useBESSData(), {
        wrapper: createWrapper(),
      });

      await waitFor(() => {
        expect(result.current.error).toBeTruthy();
      });

      expect(result.current.data).toBeUndefined();
      expect(result.current.isLoading).toBe(false);
    });

    it('handles API error responses', async () => {
      const apiError = {
        response: {
          status: 500,
          data: { detail: 'Internal server error' },
        },
      };

      vi.spyOn(api.dataApi, 'getWarningData').mockRejectedValue(apiError);

      const { result } = renderHook(() => useWarningData(), {
        wrapper: createWrapper(),
      });

      await waitFor(() => {
        expect(result.current.error).toBeTruthy();
      });
    });
  });
});
