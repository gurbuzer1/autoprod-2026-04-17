import React, { createContext, useContext, useState } from 'react';

// XSS TRADEOFF: Storing the API key in localStorage means it is accessible to any
// JavaScript running on this origin. If an XSS vulnerability exists elsewhere on
// the page, an attacker could read the key via document.cookie or localStorage.
// Mitigations: strict CSP, input sanitisation, and treating the API key as a
// low-privilege token (scoped, revocable) rather than a long-lived secret.
// An httpOnly cookie would remove JS access but requires same-origin backend.
const STORAGE_KEY = 'execsignal_api_key';

const ApiKeyContext = createContext(null);

export function ApiKeyProvider({ children }) {
  const [apiKey, setApiKeyState] = useState(() => localStorage.getItem(STORAGE_KEY) || '');

  function setApiKey(key) {
    if (key) {
      localStorage.setItem(STORAGE_KEY, key);
    } else {
      localStorage.removeItem(STORAGE_KEY);
    }
    setApiKeyState(key || '');
  }

  return (
    <ApiKeyContext.Provider value={{ apiKey, setApiKey }}>
      {children}
    </ApiKeyContext.Provider>
  );
}

export function useApiKey() {
  const ctx = useContext(ApiKeyContext);
  if (!ctx) throw new Error('useApiKey must be used within ApiKeyProvider');
  return ctx;
}
