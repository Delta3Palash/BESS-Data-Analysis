/**
 * Tests for Dashboard component
 */
import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Dashboard } from '@/components/Dashboard';
import * as useDataHooks from '@/hooks/useData';
import * as useHealthHook from '@/hooks/useHealth';

vi.mock('@/hooks/useData');
vi.mock('@/hooks/useHealth');

describe('Dashboard', () => {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
      },
    },
  });

  const wrapper = ({ children }: { children: React.ReactNode }) => (
    <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
  );

  it('shows loading state', () => {
    vi.mocked(useDataHooks.useStats).mockReturnValue({
      data: undefined,
      isLoading: true,
      error: null,
    } as any);

    vi.mocked(useDataHooks.useCurrentStatus).mockReturnValue({
      data: undefined,
      isLoading: true,
      error: null,
    } as any);

    vi.mocked(useHealthHook.useHealth).mockReturnValue({
      data: undefined,
      isLoading: true,
      error: null,
    } as any);

    render(<Dashboard />, { wrapper });

    expect(screen.getByText(/Loading dashboard/i)).toBeInTheDocument();
  });

  it('shows error state', () => {
    vi.mocked(useDataHooks.useStats).mockReturnValue({
      data: undefined,
      isLoading: false,
      error: new Error('Failed to load stats'),
    } as any);

    vi.mocked(useDataHooks.useCurrentStatus).mockReturnValue({
      data: undefined,
      isLoading: false,
      error: null,
    } as any);

    vi.mocked(useHealthHook.useHealth).mockReturnValue({
      data: undefined,
      isLoading: false,
      error: null,
    } as any);

    render(<Dashboard />, { wrapper });

    expect(screen.getByText(/Error loading dashboard/i)).toBeInTheDocument();
  });

  it('displays dashboard data when loaded', () => {
    const mockStats = {
      total_records: 1000,
      date_range: { start: '2024-01-01', end: '2024-01-31' },
      averages: { soc: 50, bmu_total_current: 100 },
    };

    const mockStatus = {
      status: 'normal',
      timestamp: '2024-01-01T12:00:00',
      metrics: { soc: 50, bmu_total_current: 100, temperature: 22 },
      warnings: [],
    };

    const mockHealth = {
      status: 'healthy',
      timestamp: '2024-01-01T12:00:00',
      services: [
        { service: 'postgresql', status: 'healthy', latency_ms: 5 },
        { service: 'redis', status: 'healthy', latency_ms: 2 },
      ],
      version: '1.0.0',
    };

    vi.mocked(useDataHooks.useStats).mockReturnValue({
      data: mockStats,
      isLoading: false,
      error: null,
    } as any);

    vi.mocked(useDataHooks.useCurrentStatus).mockReturnValue({
      data: mockStatus,
      isLoading: false,
      error: null,
    } as any);

    vi.mocked(useHealthHook.useHealth).mockReturnValue({
      data: mockHealth,
      isLoading: false,
      error: null,
    } as any);

    render(<Dashboard />, { wrapper });

    expect(screen.getByText('BESS Data Analysis Dashboard')).toBeInTheDocument();
    expect(screen.getByText(/System Status: healthy/i)).toBeInTheDocument();
    expect(screen.getByText('Current Status')).toBeInTheDocument();
    expect(screen.getByText('Data Statistics')).toBeInTheDocument();
    expect(screen.getByText('Service Health')).toBeInTheDocument();
  });

  it('displays warnings when present', () => {
    const mockStatus = {
      status: 'warning',
      timestamp: '2024-01-01T12:00:00',
      metrics: { soc: 5, bmu_total_current: 100, temperature: 22 },
      warnings: ['Low SOC', 'High temperature'],
    };

    vi.mocked(useDataHooks.useStats).mockReturnValue({
      data: { total_records: 1000, averages: { soc: 50, bmu_total_current: 100 } },
      isLoading: false,
      error: null,
    } as any);

    vi.mocked(useDataHooks.useCurrentStatus).mockReturnValue({
      data: mockStatus,
      isLoading: false,
      error: null,
    } as any);

    vi.mocked(useHealthHook.useHealth).mockReturnValue({
      data: { status: 'healthy', services: [] },
      isLoading: false,
      error: null,
    } as any);

    render(<Dashboard />, { wrapper });

    expect(screen.getByText('Low SOC')).toBeInTheDocument();
    expect(screen.getByText('High temperature')).toBeInTheDocument();
  });
});
