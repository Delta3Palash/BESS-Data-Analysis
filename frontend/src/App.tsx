import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import Navigation from './components/Navigation';
import HomePage from './pages/HomePage';
import HealthPage from './pages/HealthPage';
import './App.css';

// Create a client
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <div className="app">
          <Navigation />
          <main className="main-content">
            <Routes>
              <Route path="/" element={<HomePage />} />
              <Route path="/bess-data" element={<div className="page-placeholder">BESS Data Page (Coming Soon)</div>} />
              <Route path="/warnings" element={<div className="page-placeholder">Warnings Page (Coming Soon)</div>} />
              <Route path="/analysis" element={<div className="page-placeholder">Analysis Page (Coming Soon)</div>} />
              <Route path="/health" element={<HealthPage />} />
            </Routes>
          </main>
        </div>
      </Router>
    </QueryClientProvider>
  );
}

export default App;
