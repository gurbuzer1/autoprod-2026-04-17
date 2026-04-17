import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { ApiKeyProvider, useApiKey } from './context/ApiKeyContext';
import LandingPage from './pages/LandingPage';
import DashboardPage from './pages/DashboardPage';
import WatchlistPage from './pages/WatchlistPage';
import NavBar from './components/NavBar';

function ProtectedRoute({ children }) {
  const { apiKey } = useApiKey();
  return apiKey ? children : <Navigate to="/" replace />;
}

function AppRoutes() {
  const { apiKey } = useApiKey();
  return (
    <>
      {apiKey && <NavBar />}
      <Routes>
        <Route path="/" element={apiKey ? <Navigate to="/dashboard" replace /> : <LandingPage />} />
        <Route path="/dashboard" element={<ProtectedRoute><DashboardPage /></ProtectedRoute>} />
        <Route path="/watchlist" element={<ProtectedRoute><WatchlistPage /></ProtectedRoute>} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </>
  );
}

export default function App() {
  return (
    <ApiKeyProvider>
      <BrowserRouter>
        <AppRoutes />
      </BrowserRouter>
    </ApiKeyProvider>
  );
}
