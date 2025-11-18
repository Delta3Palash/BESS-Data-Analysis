/**
 * Main Dashboard Component
 */
import React from 'react';
import { useStats, useCurrentStatus } from '@/hooks/useData';
import { useHealth } from '@/hooks/useHealth';

export const Dashboard: React.FC = () => {
  const { data: stats, isLoading: statsLoading, error: statsError } = useStats();
  const { data: status, isLoading: statusLoading, error: statusError } = useCurrentStatus();
  const { data: health, isLoading: healthLoading } = useHealth();

  if (statsLoading || statusLoading) {
    return (
      <div className="dashboard-loading">
        <h2>Loading dashboard...</h2>
      </div>
    );
  }

  if (statsError) {
    return (
      <div className="dashboard-error">
        <h2>Error loading dashboard</h2>
        <p>{statsError instanceof Error ? statsError.message : 'Unknown error'}</p>
      </div>
    );
  }

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <h1>BESS Data Analysis Dashboard</h1>
        {health && (
          <div className={`health-indicator ${health.status}`}>
            System Status: {health.status}
          </div>
        )}
      </header>

      <div className="dashboard-grid">
        <div className="card">
          <h2>Current Status</h2>
          {status && (
            <>
              <div className={`status-badge ${status.status}`}>
                {status.status.toUpperCase()}
              </div>
              <div className="metrics">
                <div className="metric">
                  <span className="label">SOC:</span>
                  <span className="value">{status.metrics?.soc?.toFixed(1)}%</span>
                </div>
                <div className="metric">
                  <span className="label">Current:</span>
                  <span className="value">{status.metrics?.bmu_total_current?.toFixed(1)} A</span>
                </div>
                <div className="metric">
                  <span className="label">Temperature:</span>
                  <span className="value">{status.metrics?.temperature?.toFixed(1)} °C</span>
                </div>
              </div>
              {status.warnings && status.warnings.length > 0 && (
                <div className="warnings">
                  <h3>Warnings:</h3>
                  <ul>
                    {status.warnings.map((warning: string, idx: number) => (
                      <li key={idx}>{warning}</li>
                    ))}
                  </ul>
                </div>
              )}
            </>
          )}
        </div>

        <div className="card">
          <h2>Data Statistics</h2>
          {stats && (
            <div className="stats">
              <div className="stat-item">
                <span className="label">Total Records:</span>
                <span className="value">{stats.total_records?.toLocaleString()}</span>
              </div>
              <div className="stat-item">
                <span className="label">Average SOC:</span>
                <span className="value">{stats.averages?.soc?.toFixed(1)}%</span>
              </div>
              <div className="stat-item">
                <span className="label">Average Current:</span>
                <span className="value">{stats.averages?.bmu_total_current?.toFixed(1)} A</span>
              </div>
              {stats.date_range && (
                <div className="stat-item">
                  <span className="label">Date Range:</span>
                  <span className="value">
                    {stats.date_range.start && new Date(stats.date_range.start).toLocaleDateString()} -
                    {stats.date_range.end && new Date(stats.date_range.end).toLocaleDateString()}
                  </span>
                </div>
              )}
            </div>
          )}
        </div>

        <div className="card">
          <h2>Service Health</h2>
          {health && health.services && (
            <div className="services">
              {health.services.map((service: any) => (
                <div key={service.service} className="service-item">
                  <span className="service-name">{service.service}</span>
                  <span className={`service-status ${service.status}`}>
                    {service.status}
                  </span>
                  <span className="service-latency">
                    {service.latency_ms.toFixed(0)}ms
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
