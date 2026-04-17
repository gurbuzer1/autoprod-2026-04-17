import React, { useState, useEffect } from 'react';
import { apiFetch } from '../utils/apiFetch';
import FilterBar from '../components/FilterBar';
import ChangeFeed from '../components/ChangeFeed';
import EmptyState from '../components/EmptyState';
import LoadMoreButton from '../components/LoadMoreButton';

const PAGE_SIZE = 50;

export default function DashboardPage() {
  const [changes, setChanges] = useState([]);
  const [filter, setFilter] = useState('All');
  const [offset, setOffset] = useState(0);
  const [loading, setLoading] = useState(false);
  const [hasMore, setHasMore] = useState(true);
  const [error, setError] = useState('');

  async function fetchChanges(newOffset = 0, replace = false) {
    setLoading(true);
    setError('');
    try {
      const data = await apiFetch(`/api/v1/changes?limit=${PAGE_SIZE}&offset=${newOffset}`);
      if (!data) return;
      if (replace) {
        setChanges(data);
      } else {
        setChanges((prev) => [...prev, ...data]);
      }
      setHasMore(data.length === PAGE_SIZE);
      setOffset(newOffset + data.length);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchChanges(0, true);
  }, []);

  const filtered =
    filter === 'All'
      ? changes
      : changes.filter((c) => c.change_type?.toLowerCase() === filter.toLowerCase());

  return (
    <main className="max-w-4xl mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-xl font-semibold text-gray-100">Executive Changes</h2>
        <FilterBar filter={filter} setFilter={setFilter} />
      </div>

      {error && (
        <div className="mb-4 p-3 bg-red-900/40 border border-red-700 rounded-lg text-red-300 text-sm">
          {error}
        </div>
      )}

      {!loading && filtered.length === 0 ? (
        <EmptyState />
      ) : (
        <>
          <ChangeFeed changes={filtered} />
          {hasMore && (
            <LoadMoreButton
              loading={loading}
              onClick={() => fetchChanges(offset)}
            />
          )}
        </>
      )}

      {loading && changes.length === 0 && (
        <div className="text-center py-16 text-gray-500 text-sm">Loading…</div>
      )}
    </main>
  );
}
