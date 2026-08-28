import { useState, useCallback } from 'react';
import { fetchWithAuth, ENDPOINTS } from '../utils/api';

export function useApiKeys() {
  const [apiKeys, setApiKeys] = useState({ anthropic: '', ninerouter: '' });
  const [apiKeysLoading, setApiKeysLoading] = useState(true);

  const fetchApiKeys = useCallback(async () => {
    try {
      setApiKeysLoading(true);
      const res = await fetchWithAuth(ENDPOINTS.apiKeys);
      if (res.ok) {
        const data = await res.json();
        const keys = {};
        data.keys.forEach((k) => {
          keys[k.provider] = k.has_key ? '***' : '';
        });
        setApiKeys(keys);
      }
    } catch (err) {
      console.warn('Failed to load API keys from backend', err);
    } finally {
      setApiKeysLoading(false);
    }
  }, []);

  const saveApiKeys = useCallback(async () => {
    for (const [provider, value] of Object.entries(apiKeys)) {
      if (value && value !== '***') {
        await fetchWithAuth(ENDPOINTS.apiKeys, {
          method: 'POST',
          body: JSON.stringify({ provider, key: value }),
        });
      }
    }
  }, [apiKeys]);

  return { apiKeys, setApiKeys, apiKeysLoading, fetchApiKeys, saveApiKeys };
}
