import React, { useState, useEffect } from 'react';
import { apiFetch } from '../utils/apiFetch';

export default function DraftSection({ changeId, draftExists }) {
  const [draft, setDraft] = useState('');
  const [senderName, setSenderName] = useState('');
  const [productPitch, setProductPitch] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (draftExists) {
      setLoading(true);
      apiFetch(`/api/v1/changes/${changeId}/draft`)
        .then((data) => { if (data) setDraft(data.draft_body || ''); })
        .catch((e) => setError(e.message))
        .finally(() => setLoading(false));
    }
  }, [changeId, draftExists]);

  async function handleGenerate(e) {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const data = await apiFetch(`/api/v1/changes/${changeId}/draft`, {
        method: 'POST',
        body: JSON.stringify({
          ...(senderName ? { sender_name: senderName } : {}),
          ...(productPitch ? { product_pitch: productPitch } : {}),
        }),
      });
      if (data) setDraft(data.draft_body || '');
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  if (loading) {
    return (
      <div className="mt-3 text-sm text-gray-500 animate-pulse">
        {draftExists ? 'Loading draft…' : 'Generating draft…'}
      </div>
    );
  }

  if (draft) {
    return (
      <div className="mt-3">
        <label className="block text-xs font-medium text-gray-500 mb-1 uppercase tracking-wider">
          Draft Email
        </label>
        <pre className="whitespace-pre-wrap text-sm text-gray-300 bg-gray-800 border border-gray-700 rounded-lg p-4 leading-relaxed">
          {draft}
        </pre>
        <button
          onClick={() => setDraft('')}
          className="mt-2 text-xs text-gray-500 hover:text-gray-300 transition-colors"
        >
          Regenerate
        </button>
      </div>
    );
  }

  return (
    <form onSubmit={handleGenerate} className="mt-3 space-y-3">
      {error && (
        <p className="text-xs text-red-400">{error}</p>
      )}
      <div>
        <label className="block text-xs font-medium text-gray-500 mb-1">
          Your name <span className="text-gray-700">(optional)</span>
        </label>
        <input
          type="text"
          value={senderName}
          onChange={(e) => setSenderName(e.target.value)}
          placeholder="Jane Smith"
          className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-gray-100 placeholder-gray-600 focus:outline-none focus:border-indigo-500"
        />
      </div>
      <div>
        <label className="block text-xs font-medium text-gray-500 mb-1">
          Product pitch <span className="text-gray-700">(optional)</span>
        </label>
        <input
          type="text"
          value={productPitch}
          onChange={(e) => setProductPitch(e.target.value)}
          placeholder="We help CFOs cut reporting time by 40%"
          className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-gray-100 placeholder-gray-600 focus:outline-none focus:border-indigo-500"
        />
      </div>
      <button
        type="submit"
        disabled={loading}
        className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed text-white text-sm font-medium rounded-lg transition-colors"
      >
        Generate Draft
      </button>
    </form>
  );
}
