/**
 * Health Check Component
 */
import React from 'react';
import { useHealth } from '@/hooks/useHealth';

export const HealthCheck: React.FC = () => {
  const { data, isLoading, error, refetch } = useHealth();

  if (isLoading) {
    return <div className="loading">Checking system health...</div>;
  }

  if (error) {
    return (
      <div className="error">
        <h2>Error checking health</h2>
        <p>{error instanceof Error ? error.message : 'Unknown error'}</p>
        <button onClick={() => refetch()}>Retry</button>
      </div>
    );
  }

  return (
    <div className="health-check">
      <header>
        <h1>System Health</h1>
        <div className="header-actions">
          <button onClick={() => refetch()}>Refresh</button>
        </div>
      </header>

      {data && (
        <>
          <div className={`overall-status ${data.status}`}>
            <h2>Overall Status: {data.status.toUpperCase()}</h2>
            <p>Last checked: {new Date(data.timestamp).toLocaleString()}</p>
            <p>Version: {data.version}</p>
          </div>

          <div className="services-grid">
            {data.services.map((service: any) => (
              <div key={service.service} className={`service-card ${service.status}`}>
                <div className="service-header">
                  <h3>{service.service}</h3>
                  <span className={`status-badge ${service.status}`}>
                    {service.status}
                  </span>
                </div>

                <div className="service-metrics">
                  <div className="metric">
                    <span className="label">Latency:</span>
                    <span className="value">{service.latency_ms.toFixed(2)} ms</span>
                  </div>

                  {service.details && (
                    <div className="details">
                      <h4>Details:</h4>
                      <pre>{JSON.stringify(service.details, null, 2)}</pre>
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
};
