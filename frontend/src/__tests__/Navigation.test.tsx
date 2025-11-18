/**
 * Tests for Navigation component
 */
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { Navigation } from '@/components/Navigation';

describe('Navigation', () => {
  const renderNavigation = () => {
    return render(
      <BrowserRouter>
        <Navigation />
      </BrowserRouter>
    );
  };

  it('renders navigation links', () => {
    renderNavigation();

    expect(screen.getByText('Dashboard')).toBeInTheDocument();
    expect(screen.getByText('Data Explorer')).toBeInTheDocument();
    expect(screen.getByText('Analysis')).toBeInTheDocument();
    expect(screen.getByText('System Health')).toBeInTheDocument();
  });

  it('renders brand name', () => {
    renderNavigation();

    expect(screen.getByText('BESS Analysis')).toBeInTheDocument();
  });

  it('has correct link href attributes', () => {
    renderNavigation();

    const dashboardLink = screen.getByText('Dashboard').closest('a');
    const dataLink = screen.getByText('Data Explorer').closest('a');
    const analysisLink = screen.getByText('Analysis').closest('a');
    const healthLink = screen.getByText('System Health').closest('a');

    expect(dashboardLink).toHaveAttribute('href', '/');
    expect(dataLink).toHaveAttribute('href', '/data');
    expect(analysisLink).toHaveAttribute('href', '/analysis');
    expect(healthLink).toHaveAttribute('href', '/health');
  });

  it('applies active class to current route', () => {
    render(
      <BrowserRouter initialEntries={['/']}>
        <Navigation />
      </BrowserRouter>
    );

    const dashboardLink = screen.getByText('Dashboard').closest('a');
    expect(dashboardLink).toHaveClass('active');
  });
});
