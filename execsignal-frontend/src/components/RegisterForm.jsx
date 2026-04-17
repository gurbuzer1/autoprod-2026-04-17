import React, { useState } from 'react';
import { apiFetch } from '../utils/apiFetch';
import { useApiKey } from '../context/ApiKeyContext';

export default function RegisterForm({ onRegistered }) {
  const { setApiKey } = useApiKey();
  const [email, setEmail] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [generatedKey, setGeneratedKey] = useState('');

  async function handleSubmit(e) {
    e.preventDefault();
    const trimmed = email.trim();
    if (!trimmed) {
      setError('Please enter your email address.');
      return;
    }
    setLoading(true);
    setError('');
    try {
      const data = await apiFetch('/api/v1/auth/register', {
        method: 'POST',
        body: JSON.stringify({ email: trimmed }),
      });
      if (data?.api_key) {
        setGeneratedKey(data.api_key);
      }
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  function handleUseKey() {
    setApiKey(generatedKey);
  }

  if (generatedKey) {
    return (
      <div className="space-y-4">
        <div className="p-4 bg-green-900/30 border border-green-700 rounded-lg">
          <p className="text-xs font-medium text-green-400 uppercase tracking-wider mb-2">
            Your API Key
          </p>
          <p className="text-sm font-mono text-gray-100 break-all leading-relaxed">
            {generatedKey}
          </p>
          <p className="mt-2 text-xs text-gray-500">
            Save this key — it will not be shown again.
          </p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={handleUseKey}
            className="flex-1 py-2.5 bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold rounded-lg transition-colors"
          >
            Sign in with this key
          </button>
          <button
            onClick={onRegistered}
            className="flex-1 py-2.5 bg-gray-800 hover:bg-gray-700 border border-gray-700 text-gray-300 text-sm font-medium rounded-lg transition-colors"
          >
            Sign in manually
          </button>
        </div>
      </div>
    );
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-400 mb-1.5">Email</label>
        <input
          type="email"
          value={email}
          onChange={(e) => { setEmail(e.target.value); setError(''); }}
          placeholder="you@company.com"
          required
          className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2.5 text-sm text-gray-100 placeholder-gray-600 focus:outline-none focus:border-indigo-500"
          autoComplete="email"
        />
      </div>
      {error && <p className="text-xs text-red-400">{error}</p>}
      <button
        type="submit"
        disabled={loading}
        className="w-full py-2.5 bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed text-white text-sm font-semibold rounded-lg transition-colors"
      >
        {loading ? 'Creating account…' : 'Create Account'}
      </button>
    </form>
  );
}
