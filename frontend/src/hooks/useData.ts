/**
 * Hooks for BESS data fetching
 */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { apiClient } from '@/services/api';

export const useDataQuery = (params: {
  start_time?: string;
  end_time?: string;
  limit?: number;
  offset?: number;
}) => {
  return useQuery({
    queryKey: ['data', params],
    queryFn: () => apiClient.queryData(params),
    enabled: true,
  });
};

export const useStats = () => {
  return useQuery({
    queryKey: ['stats'],
    queryFn: () => apiClient.getStats(),
    refetchInterval: 60000, // Refetch every minute
  });
};

export const useCurrentStatus = () => {
  return useQuery({
    queryKey: ['currentStatus'],
    queryFn: () => apiClient.getCurrentStatus(),
    refetchInterval: 10000, // Refetch every 10 seconds
  });
};

export const useAnomalyDetection = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (params: {
      analysis_type: string;
      start_time?: string;
      end_time?: string;
    }) => apiClient.detectAnomalies(params),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['anomalies'] });
    },
  });
};
