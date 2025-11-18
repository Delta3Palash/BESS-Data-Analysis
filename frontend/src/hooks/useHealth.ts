/**
 * Hook for health check data
 */
import { useQuery } from '@tanstack/react-query';
import { apiClient } from '@/services/api';

export const useHealth = () => {
  return useQuery({
    queryKey: ['health'],
    queryFn: () => apiClient.checkHealth(),
    refetchInterval: 30000, // Refetch every 30 seconds
    retry: 3,
  });
};
