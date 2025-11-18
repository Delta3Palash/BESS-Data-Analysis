/**
 * Navigation Component
 */
import React from 'react';
import { Link, useLocation } from 'react-router-dom';

export const Navigation: React.FC = () => {
  const location = useLocation();

  const isActive = (path: string) => {
    return location.pathname === path ? 'active' : '';
  };

  return (
    <nav className="navigation">
      <div className="nav-brand">
        <h1>BESS Analysis</h1>
      </div>
      <ul className="nav-links">
        <li>
          <Link to="/" className={isActive('/')}>
            Dashboard
          </Link>
        </li>
        <li>
          <Link to="/data" className={isActive('/data')}>
            Data Explorer
          </Link>
        </li>
        <li>
          <Link to="/analysis" className={isActive('/analysis')}>
            Analysis
          </Link>
        </li>
        <li>
          <Link to="/health" className={isActive('/health')}>
            System Health
          </Link>
        </li>
      </ul>
    </nav>
  );
};
