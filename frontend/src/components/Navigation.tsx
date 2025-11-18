import { Link, useLocation } from 'react-router-dom';
import { useHealth } from '../hooks/useHealth';
import './Navigation.css';

const Navigation = () => {
  const location = useLocation();
  const { data: health } = useHealth();

  const isActive = (path: string) => location.pathname === path;

  return (
    <nav className="navigation" role="navigation" aria-label="Main navigation">
      <div className="nav-container">
        <div className="nav-brand">
          <h1>BESS Data Analysis</h1>
          {health && (
            <span
              className={`health-indicator ${health.status === 'healthy' ? 'healthy' : 'degraded'}`}
              title={`Status: ${health.status}`}
              data-testid="health-indicator"
            >
              {health.status === 'healthy' ? '🟢' : '🟡'}
            </span>
          )}
        </div>

        <ul className="nav-links" role="menubar">
          <li role="none">
            <Link
              to="/"
              className={isActive('/') ? 'active' : ''}
              role="menuitem"
              aria-current={isActive('/') ? 'page' : undefined}
            >
              Dashboard
            </Link>
          </li>
          <li role="none">
            <Link
              to="/bess-data"
              className={isActive('/bess-data') ? 'active' : ''}
              role="menuitem"
              aria-current={isActive('/bess-data') ? 'page' : undefined}
            >
              BESS Data
            </Link>
          </li>
          <li role="none">
            <Link
              to="/warnings"
              className={isActive('/warnings') ? 'active' : ''}
              role="menuitem"
              aria-current={isActive('/warnings') ? 'page' : undefined}
            >
              Warnings
            </Link>
          </li>
          <li role="none">
            <Link
              to="/analysis"
              className={isActive('/analysis') ? 'active' : ''}
              role="menuitem"
              aria-current={isActive('/analysis') ? 'page' : undefined}
            >
              Analysis
            </Link>
          </li>
          <li role="none">
            <Link
              to="/health"
              className={isActive('/health') ? 'active' : ''}
              role="menuitem"
              aria-current={isActive('/health') ? 'page' : undefined}
            >
              System Health
            </Link>
          </li>
        </ul>
      </div>
    </nav>
  );
};

export default Navigation;
