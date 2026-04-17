import React from 'react';

export default function LoadMoreButton({ loading, onClick }) {
  return (
    <div className="mt-6 text-center">
      <button
        onClick={onClick}
        disabled={loading}
        className="px-6 py-2 bg-gray-800 hover:bg-gray-700 disabled:opacity-50 disabled:cursor-not-allowed border border-gray-700 text-sm text-gray-300 font-medium rounded-lg transition-colors"
      >
        {loading ? 'Loading…' : 'Load more'}
      </button>
    </div>
  );
}
