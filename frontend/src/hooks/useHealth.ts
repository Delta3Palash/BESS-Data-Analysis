import { useQuery } from '@tanstack/react-query';
import { healthApi } from '../services/api';

export const useHealth = () => {
  return useQuery({
    queryKey: ['health'],
    queryFn: async () => {
      const response = await healthApi.getHealth();
      return response.data;
    },
    refetchInterval: 30000, // Refetch every 30 seconds
    retry: 3,
  });
};

export const useDetailedHealth = () => {
  return useQuery({
    queryKey: ['health', 'detailed'],
    queryFn: async () => {
      const response = await healthApi.getDetailedHealth();
      return response.data;
    },
    refetchInterval: 60000, // Refetch every minute
    retry: 2,
  });
};
