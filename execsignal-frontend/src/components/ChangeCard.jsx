import React, { useState } from 'react';
import DraftSection from './DraftSection';

function badgeClass(changeType) {
  const t = changeType?.toLowerCase();
  if (t === 'appointed') return 'bg-green-900/50 text-green-400 border-green-700';
  if (t === 'departed') return 'bg-red-900/50 text-red-400 border-red-700';
  return 'bg-gray-800 text-gray-400 border-gray-700';
}

export default function ChangeCard({ change }) {
  const [expanded, setExpanded] = useState(false);

  const {
    id,
    company_name,
    ticker,
    executive_name,
    role,
    change_type,
    filing_date,
    summary,
    draft_exists,
  } = change;

  const formattedDate = filing_date
    ? new Date(filing_date).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
      })
    : '—';

  return (
    <div className="bg-gray-900 border border-gray-800 rounded-xl p-5 hover:border-gray-700 transition-colors">
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <span className="text-gray-100 font-semibold truncate">{executive_name}</span>
            <span
              className={`inline-flex items-center px-2 py-0.5 rounded border text-xs font-medium ${badgeClass(change_type)}`}
            >
              {change_type || 'Unknown'}
            </span>
          </div>
          <p className="mt-1 text-sm text-gray-400">
            {role} &mdash;{' '}
            <span className="text-indigo-400 font-medium">{company_name}</span>
            {ticker && (
              <span className="ml-1 text-gray-600 text-xs">({ticker})</span>
            )}
          </p>
          {summary && (
            <p className="mt-2 text-sm text-gray-500 line-clamp-2">{summary}</p>
          )}
        </div>
        <div className="flex-shrink-0 text-right">
          <p className="text-xs text-gray-600">{formattedDate}</p>
        </div>
      </div>

      <div className="mt-4">
        <button
          onClick={() => setExpanded((e) => !e)}
          className="text-xs font-medium text-indigo-400 hover:text-indigo-300 transition-colors"
        >
          {expanded ? 'Hide draft' : 'Generate Outreach Draft'}
        </button>
      </div>

      {expanded && (
        <DraftSection changeId={id} draftExists={draft_exists} />
      )}
    </div>
  );
}
