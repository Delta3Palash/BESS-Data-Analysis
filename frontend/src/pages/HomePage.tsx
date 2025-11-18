import { useBESSStats, useWarningStats } from '../hooks/useData';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';
import './HomePage.css';

const HomePage = () => {
  const { data: bessStats, isLoading: bessLoading, error: bessError, refetch: refetchBESS } = useBESSStats();
  const { data: warningStats, isLoading: warningLoading, error: warningError, refetch: refetchWarnings } = useWarningStats();

  if (bessLoading || warningLoading) {
    return <LoadingSpinner message="Loading dashboard data..." />;
  }

  if (bessError || warningError) {
    return (
      <ErrorMessage
        message="Failed to load dashboard data"
        onRetry={() => {
          refetchBESS();
          refetchWarnings();
        }}
      />
    );
  }

  return (
    <div className="home-page">
      <header className="page-header">
        <h2>BESS Data Analysis Dashboard</h2>
        <p>Battery Energy Storage System Monitoring and Analysis</p>
      </header>

      <div className="stats-grid">
        <div className="stat-card">
          <h3>BESS Operational Data</h3>
          <div className="stat-value">{bessStats?.total_records.toLocaleString()}</div>
          <div className="stat-label">Total Records</div>
          {bessStats?.soc_range && (
            <div className="stat-detail">
              SOC Range: {bessStats.soc_range.min}% - {bessStats.soc_range.max}%
            </div>
          )}
        </div>

        <div className="stat-card">
          <h3>Warning Data</h3>
          <div className="stat-value">{warningStats?.total_records.toLocaleString()}</div>
          <div className="stat-label">Total Records</div>
          {warningStats?.soc_range && 'total_warnings' in warningStats.soc_range && (
            <div className="stat-detail">
              Warnings: {(warningStats.soc_range as any).total_warnings} (
              {(warningStats.soc_range as any).warning_rate}%)
            </div>
          )}
        </div>

        <div className="stat-card">
          <h3>Data Range</h3>
          {bessStats?.date_range.min && bessStats.date_range.max && (
            <>
              <div className="stat-value">
                {new Date(bessStats.date_range.min).toLocaleDateString()}
              </div>
              <div className="stat-label">Start Date</div>
              <div className="stat-detail">
                End: {new Date(bessStats.date_range.max).toLocaleDateString()}
              </div>
            </>
          )}
        </div>

        <div className="stat-card">
          <h3>System Status</h3>
          <div className="stat-value">🟢</div>
          <div className="stat-label">Operational</div>
          <div className="stat-detail">All systems nominal</div>
        </div>
      </div>

      <div className="info-section">
        <h3>About This Dashboard</h3>
        <p>
          This dashboard provides comprehensive analysis of Battery Energy Storage System (BESS) data,
          including operational fault detection and warning analysis.
        </p>
        <ul>
          <li><strong>Task 1:</strong> Operational fault detection - identifying flat SOC periods, SBMU violations, and current imbalances</li>
          <li><strong>Task 2:</strong> Warning analysis - analyzing SOC and voltage deviation conditions</li>
        </ul>
      </div>
    </div>
  );
};

export default HomePage;
