export const API_BASE = 'http://localhost:8000';

export const ENDPOINTS = {
  sessions: '/api/v1/sessions',
  models: '/api/v1/models',
  facts: '/api/v1/facts',
  stats: '/api/v1/stats',
  recent: '/api/v1/recent',
  chat: '/api/v1/chat',
  remember: '/api/v1/remember',
  webFetch: '/api/v1/web-fetch',
  apiKeys: '/api/v1/api-keys',
  agents: '/api/v1/agent/list',
  voiceStt: '/api/v1/voice/speech-to-text',
  voiceTts: '/api/v1/voice/text-to-speech',
};

export function fetchWithAuth(path, options = {}) {
  const token = localStorage.getItem('orion_token');
  const user = localStorage.getItem('orion_user');

  const headers = { ...(options.headers || {}) };
  const isFormData =
    typeof FormData !== 'undefined' && options.body instanceof FormData;

  if (!headers['Content-Type'] && !isFormData) {
    headers['Content-Type'] = 'application/json';
  }
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  } else if (user) {
    // Fallback para MVP: envia username como X-User-Id
    headers['X-User-Id'] = user;
  }

  return fetch(`${API_BASE}${path}`, { ...options, headers });
}
