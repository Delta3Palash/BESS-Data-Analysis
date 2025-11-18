import { useDetailedHealth } from '../hooks/useHealth';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';
import './HealthPage.css';

const HealthPage = () => {
  const { data: health, isLoading, error, refetch } = useDetailedHealth();

  if (isLoading) {
    return <LoadingSpinner message="Checking system health..." />;
  }

  if (error) {
    return <ErrorMessage message="Failed to load health status" onRetry={refetch} />;
  }

  if (!health) {
    return null;
  }

  const getStatusColor = (healthy: boolean) => (healthy ? '#48bb78' : '#f56565');
  const getStatusText = (healthy: boolean) => (healthy ? 'Healthy' : 'Unhealthy');

  return (
    <div className="health-page">
      <header className="page-header">
        <h2>System Health</h2>
        <p>Monitor external dependencies and service status</p>
      </header>

      <div className="health-overview">
        <div className={`status-badge ${health.status}`}>
          {health.status.toUpperCase()}
        </div>
        <div className="health-meta">
          <div>Version: {health.version}</div>
          <div>Environment: {health.environment}</div>
          <div>Timestamp: {new Date(health.timestamp).toLocaleString()}</div>
        </div>
      </div>

      <div className="dependencies-grid">
        {Object.entries(health.dependencies).map(([name, status]) => (
          <div key={name} className="dependency-card">
            <div className="dependency-header">
              <h3>{name.charAt(0).toUpperCase() + name.slice(1)}</h3>
              <div
                className="status-indicator"
                style={{ backgroundColor: getStatusColor(status.healthy) }}
                title={getStatusText(status.healthy)}
              ></div>
            </div>

            <div className="dependency-body">
              <div className="dependency-status">
                <strong>Status:</strong> {getStatusText(status.healthy)}
              </div>

              {status.latency_ms !== undefined && (
                <div className="dependency-latency">
                  <strong>Latency:</strong> {status.latency_ms.toFixed(2)}ms
                </div>
              )}

              {status.error && (
                <div className="dependency-error">
                  <strong>Error:</strong> {status.error}
                </div>
              )}
            </div>
          </div>
        ))}
      </div>

      <button onClick={() => refetch()} className="refresh-button">
        Refresh Health Status
      </button>
    </div>
  );
};

export default HealthPage;
