import './LoadingSpinner.css';

interface LoadingSpinnerProps {
  message?: string;
}

const LoadingSpinner = ({ message = 'Loading...' }: LoadingSpinnerProps) => {
  return (
    <div className="loading-container" data-testid="loading-spinner">
      <div className="spinner" aria-label="Loading"></div>
      <p>{message}</p>
    </div>
  );
};

export default LoadingSpinner;
