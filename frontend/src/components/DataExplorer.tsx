/**
 * Data Explorer Component
 */
import React, { useState } from 'react';
import { useDataQuery } from '@/hooks/useData';

export const DataExplorer: React.FC = () => {
  const [limit, setLimit] = useState(100);
  const [offset, setOffset] = useState(0);

  const { data, isLoading, error, isFetching } = useDataQuery({ limit, offset });

  const handlePrevPage = () => {
    if (offset >= limit) {
      setOffset(offset - limit);
    }
  };

  const handleNextPage = () => {
    if (data && offset + limit < data.total_count) {
      setOffset(offset + limit);
    }
  };

  if (isLoading) {
    return <div className="loading">Loading data...</div>;
  }

  if (error) {
    return (
      <div className="error">
        <h2>Error loading data</h2>
        <p>{error instanceof Error ? error.message : 'Unknown error'}</p>
      </div>
    );
  }

  return (
    <div className="data-explorer">
      <header>
        <h1>Data Explorer</h1>
        <div className="data-info">
          {data && (
            <span>
              Showing {offset + 1} - {Math.min(offset + limit, data.total_count)} of {data.total_count} records
            </span>
          )}
        </div>
      </header>

      <div className="data-table-container">
        {data && data.data && data.data.length > 0 ? (
          <table className="data-table">
            <thead>
              <tr>
                <th>Timestamp</th>
                <th>SOC (%)</th>
                <th>Current (A)</th>
                <th>Voltage Dev (mV)</th>
                <th>Temperature (°C)</th>
              </tr>
            </thead>
            <tbody>
              {data.data.map((row: any, idx: number) => (
                <tr key={row.id || idx}>
                  <td>{new Date(row.timestamp).toLocaleString()}</td>
                  <td>{row.soc?.toFixed(1)}</td>
                  <td>{row.bmu_total_current?.toFixed(1)}</td>
                  <td>{row.rack_voltage_deviation_mv?.toFixed(1) || 'N/A'}</td>
                  <td>{row.temperature?.toFixed(1) || 'N/A'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <div className="no-data">No data available</div>
        )}
      </div>

      <div className="pagination">
        <button onClick={handlePrevPage} disabled={offset === 0 || isFetching}>
          Previous
        </button>
        <span>
          Page {Math.floor(offset / limit) + 1} of {data ? Math.ceil(data.total_count / limit) : 1}
        </span>
        <button
          onClick={handleNextPage}
          disabled={!data || offset + limit >= data.total_count || isFetching}
        >
          Next
        </button>
      </div>
    </div>
  );
};
