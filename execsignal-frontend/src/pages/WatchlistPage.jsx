import React, { useState, useEffect } from 'react';
import { apiFetch } from '../utils/apiFetch';
import WatchlistInput from '../components/WatchlistInput';
import WatchlistItem from '../components/WatchlistItem';

export default function WatchlistPage() {
  const [watchlist, setWatchlist] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    apiFetch('/api/v1/watchlist')
      .then((data) => { if (data) setWatchlist(data); })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  async function handleAdd(ticker) {
    const upper = ticker.trim().toUpperCase();
    if (!upper) return;
    if (watchlist.some((w) => w.ticker === upper)) return;

    const previous = watchlist;
    // Optimistic update
    setWatchlist((prev) => [...prev, { ticker: upper }]);
    try {
      await apiFetch('/api/v1/watchlist', {
        method: 'POST',
        body: JSON.stringify({ ticker: upper }),
      });
    } catch (e) {
      setWatchlist(previous);
      setError(e.message);
    }
  }

  async function handleRemove(ticker) {
    const previous = watchlist;
    // Optimistic update
    setWatchlist((prev) => prev.filter((w) => w.ticker !== ticker));
    try {
      await apiFetch(`/api/v1/watchlist/${ticker}`, { method: 'DELETE' });
    } catch (e) {
      setWatchlist(previous);
      setError(e.message);
    }
  }

  return (
    <main className="max-w-2xl mx-auto px-4 py-8">
      <h2 className="text-xl font-semibold text-gray-100 mb-6">Watchlist</h2>

      {error && (
        <div className="mb-4 p-3 bg-red-900/40 border border-red-700 rounded-lg text-red-300 text-sm">
          {error}
          <button onClick={() => setError('')} className="ml-2 underline text-red-400">dismiss</button>
        </div>
      )}

      <WatchlistInput onAdd={handleAdd} />

      {loading ? (
        <div className="text-center py-12 text-gray-500 text-sm">Loading…</div>
      ) : watchlist.length === 0 ? (
        <div className="text-center py-12 text-gray-500 text-sm">
          No tickers yet. Add one above to start tracking executive changes.
        </div>
      ) : (
        <ul className="mt-4 space-y-2">
          {watchlist.map((item) => (
            <WatchlistItem key={item.ticker} item={item} onRemove={handleRemove} />
          ))}
        </ul>
      )}
    </main>
  );
}
