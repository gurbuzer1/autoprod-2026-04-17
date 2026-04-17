import React from 'react';

const FILTERS = ['All', 'Appointed', 'Departed'];

export default function FilterBar({ filter, setFilter }) {
  return (
    <div className="flex gap-1 bg-gray-900 rounded-lg p-1 border border-gray-800">
      {FILTERS.map((f) => (
        <button
          key={f}
          onClick={() => setFilter(f)}
          className={`px-3 py-1 text-sm rounded-md font-medium transition-colors ${
            filter === f
              ? 'bg-indigo-600 text-white'
              : 'text-gray-400 hover:text-gray-200'
          }`}
        >
          {f}
        </button>
      ))}
    </div>
  );
}
