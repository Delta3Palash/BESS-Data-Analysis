/**
 * Analysis Component
 */
import React, { useState } from 'react';
import { useAnomalyDetection } from '@/hooks/useData';

export const Analysis: React.FC = () => {
  const { mutate, data, isLoading, error } = useAnomalyDetection();
  const [analysisType] = useState('anomaly_detection');

  const handleRunAnalysis = () => {
    mutate({ analysis_type: analysisType });
  };

  return (
    <div className="analysis">
      <header>
        <h1>BESS Analysis</h1>
      </header>

      <div className="analysis-controls">
        <button onClick={handleRunAnalysis} disabled={isLoading}>
          {isLoading ? 'Running Analysis...' : 'Detect Anomalies'}
        </button>
      </div>

      {error && (
        <div className="error">
          <h2>Error running analysis</h2>
          <p>{error instanceof Error ? error.message : 'Unknown error'}</p>
        </div>
      )}

      {data && (
        <div className="analysis-results">
          <div className="summary-card">
            <h2>Analysis Summary</h2>
            <div className="summary-stats">
              <div className="stat">
                <span className="label">Data Points Analyzed:</span>
                <span className="value">{data.data_points_analyzed}</span>
              </div>
              <div className="stat">
                <span className="label">Total Anomalies:</span>
                <span className="value">{data.summary.total_anomalies}</span>
              </div>
            </div>

            {data.summary.by_severity && (
              <div className="severity-breakdown">
                <h3>By Severity:</h3>
                {Object.entries(data.summary.by_severity).map(([severity, count]) => (
                  <div key={severity} className="severity-item">
                    <span className={`badge ${severity}`}>{severity}</span>
                    <span className="count">{count as number}</span>
                  </div>
                ))}
              </div>
            )}

            {data.summary.by_type && (
              <div className="type-breakdown">
                <h3>By Type:</h3>
                {Object.entries(data.summary.by_type).map(([type, count]) => (
                  <div key={type} className="type-item">
                    <span className="type-name">{type.replace(/_/g, ' ')}</span>
                    <span className="count">{count as number}</span>
                  </div>
                ))}
              </div>
            )}
          </div>

          {data.recommendations && data.recommendations.length > 0 && (
            <div className="recommendations-card">
              <h2>Recommendations</h2>
              <ul>
                {data.recommendations.map((rec: string, idx: number) => (
                  <li key={idx}>{rec}</li>
                ))}
              </ul>
            </div>
          )}

          {data.anomalies && data.anomalies.length > 0 && (
            <div className="anomalies-card">
              <h2>Detected Anomalies</h2>
              <div className="anomalies-list">
                {data.anomalies.slice(0, 20).map((anomaly: any, idx: number) => (
                  <div key={idx} className={`anomaly-item ${anomaly.severity}`}>
                    <div className="anomaly-header">
                      <span className="timestamp">
                        {new Date(anomaly.timestamp).toLocaleString()}
                      </span>
                      <span className={`severity-badge ${anomaly.severity}`}>
                        {anomaly.severity}
                      </span>
                    </div>
                    <div className="anomaly-type">{anomaly.anomaly_type.replace(/_/g, ' ')}</div>
                    <div className="anomaly-description">{anomaly.description}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
