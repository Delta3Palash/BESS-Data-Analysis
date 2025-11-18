import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import Navigation from '../src/components/Navigation';
import * as healthHooks from '../src/hooks/useHealth';

// Create a wrapper with all necessary providers
const createWrapper = () => {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
      },
    },
  });

  return ({ children }: { children: React.ReactNode }) => (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>{children}</BrowserRouter>
    </QueryClientProvider>
  );
};

describe('Navigation Component', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders navigation links correctly', () => {
    // Mock useHealth hook
    vi.spyOn(healthHooks, 'useHealth').mockReturnValue({
      data: {
        status: 'healthy',
        timestamp: '2024-01-01T00:00:00Z',
        version: '1.0.0',
        environment: 'test',
      },
      isLoading: false,
      error: null,
    } as any);

    render(<Navigation />, { wrapper: createWrapper() });

    // Check that all navigation links are present
    expect(screen.getByText('Dashboard')).toBeInTheDocument();
    expect(screen.getByText('BESS Data')).toBeInTheDocument();
    expect(screen.getByText('Warnings')).toBeInTheDocument();
    expect(screen.getByText('Analysis')).toBeInTheDocument();
    expect(screen.getByText('System Health')).toBeInTheDocument();
  });

  it('displays health indicator when health data is available', () => {
    vi.spyOn(healthHooks, 'useHealth').mockReturnValue({
      data: {
        status: 'healthy',
        timestamp: '2024-01-01T00:00:00Z',
        version: '1.0.0',
        environment: 'test',
      },
      isLoading: false,
      error: null,
    } as any);

    render(<Navigation />, { wrapper: createWrapper() });

    const healthIndicator = screen.getByTestId('health-indicator');
    expect(healthIndicator).toBeInTheDocument();
    expect(healthIndicator).toHaveClass('healthy');
  });

  it('displays degraded status indicator when system is not healthy', () => {
    vi.spyOn(healthHooks, 'useHealth').mockReturnValue({
      data: {
        status: 'degraded',
        timestamp: '2024-01-01T00:00:00Z',
        version: '1.0.0',
        environment: 'test',
      },
      isLoading: false,
      error: null,
    } as any);

    render(<Navigation />, { wrapper: createWrapper() });

    const healthIndicator = screen.getByTestId('health-indicator');
    expect(healthIndicator).toHaveClass('degraded');
  });

  it('renders navigation with proper aria labels', () => {
    vi.spyOn(healthHooks, 'useHealth').mockReturnValue({
      data: null,
      isLoading: false,
      error: null,
    } as any);

    render(<Navigation />, { wrapper: createWrapper() });

    const nav = screen.getByRole('navigation');
    expect(nav).toHaveAttribute('aria-label', 'Main navigation');

    const menubar = screen.getByRole('menubar');
    expect(menubar).toBeInTheDocument();
  });

  it('handles missing health data gracefully', () => {
    vi.spyOn(healthHooks, 'useHealth').mockReturnValue({
      data: null,
      isLoading: false,
      error: null,
    } as any);

    render(<Navigation />, { wrapper: createWrapper() });

    // Navigation should still render
    expect(screen.getByText('Dashboard')).toBeInTheDocument();
  });

  it('handles health loading state', () => {
    vi.spyOn(healthHooks, 'useHealth').mockReturnValue({
      data: null,
      isLoading: true,
      error: null,
    } as any);

    render(<Navigation />, { wrapper: createWrapper() });

    // Should not show health indicator while loading
    expect(screen.queryByTestId('health-indicator')).not.toBeInTheDocument();
  });

  it('handles health error state', () => {
    vi.spyOn(healthHooks, 'useHealth').mockReturnValue({
      data: null,
      isLoading: false,
      error: new Error('Health check failed'),
    } as any);

    render(<Navigation />, { wrapper: createWrapper() });

    // Navigation should still render even with health check error
    expect(screen.getByText('Dashboard')).toBeInTheDocument();
  });
});
