import React from 'react';

export default function WatchlistItem({ item, onRemove }) {
  const statusColor =
    item.cik_status === 'active'
      ? 'text-green-400'
      : item.cik_status === 'pending'
      ? 'text-yellow-400'
      : 'text-gray-600';

  return (
    <li className="flex items-center justify-between bg-gray-900 border border-gray-800 rounded-lg px-4 py-3">
      <div className="flex items-center gap-3">
        <span className="text-gray-100 font-semibold text-sm tracking-wide">{item.ticker}</span>
        {item.cik_status && (
          <span className={`text-xs capitalize ${statusColor}`}>{item.cik_status}</span>
        )}
      </div>
      <button
        onClick={() => onRemove(item.ticker)}
        aria-label={`Remove ${item.ticker}`}
        className="text-gray-600 hover:text-red-400 transition-colors p-1 rounded"
      >
        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
        </svg>
      </button>
    </li>
  );
}
