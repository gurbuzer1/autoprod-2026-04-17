import React from 'react';

export default function EmptyState() {
  return (
    <div className="text-center py-20 px-4">
      <div className="inline-flex items-center justify-center w-14 h-14 rounded-full bg-gray-800 mb-4">
        <svg className="w-7 h-7 text-gray-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M12 6v6l4 2m5-2a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      </div>
      <h3 className="text-gray-300 font-medium mb-2">No executive changes detected yet</h3>
      <p className="text-gray-500 text-sm max-w-sm mx-auto">
        Changes are checked every 6 hours — check back soon. Make sure you have companies on your{' '}
        <a href="/watchlist" className="text-indigo-400 hover:text-indigo-300 underline">watchlist</a>.
      </p>
    </div>
  );
}
