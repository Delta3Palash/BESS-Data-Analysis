import { useQuery } from '@tanstack/react-query';
import { dataApi, analysisApi } from '../services/api';

export const useBESSData = (params?: Parameters<typeof dataApi.getBESSData>[0]) => {
  return useQuery({
    queryKey: ['bess-data', params],
    queryFn: async () => {
      const response = await dataApi.getBESSData(params);
      return response.data;
    },
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
};

export const useWarningData = (params?: Parameters<typeof dataApi.getWarningData>[0]) => {
  return useQuery({
    queryKey: ['warning-data', params],
    queryFn: async () => {
      const response = await dataApi.getWarningData(params);
      return response.data;
    },
    staleTime: 5 * 60 * 1000,
  });
};

export const useBESSStats = () => {
  return useQuery({
    queryKey: ['bess-stats'],
    queryFn: async () => {
      const response = await dataApi.getBESSStats();
      return response.data;
    },
    staleTime: 10 * 60 * 1000, // 10 minutes
  });
};

export const useWarningStats = () => {
  return useQuery({
    queryKey: ['warning-stats'],
    queryFn: async () => {
      const response = await dataApi.getWarningStats();
      return response.data;
    },
    staleTime: 10 * 60 * 1000,
  });
};

export const useWarningsBySOC = () => {
  return useQuery({
    queryKey: ['warnings-by-soc'],
    queryFn: async () => {
      const response = await analysisApi.analyzeWarningsBySOC();
      return response.data;
    },
  });
};

export const useWarningsByDay = (params?: Parameters<typeof analysisApi.analyzeWarningsByDay>[0]) => {
  return useQuery({
    queryKey: ['warnings-by-day', params],
    queryFn: async () => {
      const response = await analysisApi.analyzeWarningsByDay(params);
      return response.data;
    },
  });
};
