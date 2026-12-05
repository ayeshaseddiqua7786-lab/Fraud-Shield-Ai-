const API_BASE = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '');

async function request(path, options = {}) {
  const token = localStorage.getItem('fraud_shield_token');
  const headers = new Headers(options.headers || {});
  if (token) headers.set('Authorization', `Bearer ${token}`);
  if (options.body && !(options.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }
  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  const contentType = res.headers.get('content-type') || '';
  const data = contentType.includes('application/json')
    ? await res.json()
    : { detail: await res.text() };

  if (!res.ok) {
    throw new Error(data.detail || `Request failed with status ${res.status}`);
  }
  return data;
}

export const api = {
  register: (payload) =>
    request('/api/auth/register', { method: 'POST', body: JSON.stringify(payload) }),
  verifyEmail: (payload) =>
    request('/api/auth/verify-email', { method: 'POST', body: JSON.stringify(payload) }),
  resendVerification: (email) =>
    request('/api/auth/resend-verification', {
      method: 'POST',
      body: JSON.stringify({ email }),
    }),
  login: (payload) =>
    request('/api/auth/login', { method: 'POST', body: JSON.stringify(payload) }),
  forgotPassword: (email) =>
    request('/api/auth/forgot-password', {
      method: 'POST',
      body: JSON.stringify({ email }),
    }),
  resetPassword: (payload) =>
    request('/api/auth/reset-password', { method: 'POST', body: JSON.stringify(payload) }),
  getMe: () => request('/api/auth/me'),
  updateProfile: (payload) =>
    request('/api/auth/profile', { method: 'PATCH', body: JSON.stringify(payload) }),
  logout: () => request('/api/auth/logout', { method: 'POST' }),
  getHealth: () => request('/api/health'),
  getStats: () => request('/api/stats'),
  getHistory: (riskLevel = '') =>
    request(`/api/history${riskLevel ? `?risk_level=${encodeURIComponent(riskLevel)}` : ''}`),
  deleteHistoryItem: (scanId) => request(`/api/history/${scanId}`, { method: 'DELETE' }),
  clearHistory: () => request('/api/history', { method: 'DELETE' }),

  analyzeMessage: (payload) =>
    request('/api/analyze/message', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),

  analyzeUrl: (payload) =>
    request('/api/analyze/url', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),

  analyzeEmail: (payload) =>
    request('/api/analyze/email', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),

  analyzePhone: (payload) =>
    request('/api/analyze/phone', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),

  analyzeImage: (file, context = '') => {
    const form = new FormData();
    form.append('file', file);
    form.append('context', context);
    return request('/api/analyze/image', { method: 'POST', body: form });
  },

  analyzeAudio: ({ file = null, transcript = '', context = '' }) => {
    const form = new FormData();
    if (file) form.append('file', file);
    if (transcript) form.append('transcript', transcript);
    if (context) form.append('context', context);
    return request('/api/analyze/audio', { method: 'POST', body: form });
  },

  getReports: () => request('/api/reports'),
  createReport: (payload) =>
    request('/api/reports', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),

  getDemoScenarios: () => request('/api/demo/scenarios'),
};
