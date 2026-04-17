import React from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { useApiKey } from '../context/ApiKeyContext';

export default function NavBar() {
  const { setApiKey } = useApiKey();
  const navigate = useNavigate();

  function handleLogout() {
    setApiKey('');
    navigate('/');
  }

  const linkClass = ({ isActive }) =>
    `text-sm font-medium transition-colors ${
      isActive ? 'text-indigo-400' : 'text-gray-400 hover:text-gray-100'
    }`;

  return (
    <nav className="border-b border-gray-800 bg-gray-950">
      <div className="max-w-4xl mx-auto px-4 h-14 flex items-center justify-between">
        <div className="flex items-center gap-6">
          <span className="text-indigo-400 font-bold text-lg tracking-tight">ExecSignal</span>
          <NavLink to="/dashboard" className={linkClass}>Feed</NavLink>
          <NavLink to="/watchlist" className={linkClass}>Watchlist</NavLink>
        </div>
        <button
          onClick={handleLogout}
          className="text-sm text-gray-500 hover:text-red-400 transition-colors"
        >
          Sign out
        </button>
      </div>
    </nav>
  );
}
