const API_BASE = '/api/v1';

export function getStoredToken(): string | null {
  return localStorage.getItem('mivop_token');
}

export async function apiFetch<T = any>(
  path: string,
  options: RequestInit = {},
  tenantId?: string | null,
): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers || {});
  if (token) {
    headers.set('Authorization', `Bearer ${token}`);
  }
  if (!(options.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  let url = `${API_BASE}${path}`;
  if (tenantId) {
    url += (url.includes('?') ? '&' : '?') + `tenant_id=${encodeURIComponent(tenantId)}`;
  }

  const res = await fetch(url, { ...options, headers });
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const err = await res.json();
      detail = err.detail || detail;
    } catch {
      // ignore non-JSON error
    }
    throw new Error(detail);
  }
  return res.json();
}

export async function downloadBlob(path: string, filename: string, tenantId?: string | null): Promise<void> {
  const token = getStoredToken();
  let url = `${API_BASE}${path}`;
  if (tenantId) {
    url += (url.includes('?') ? '&' : '?') + `tenant_id=${encodeURIComponent(tenantId)}`;
  }
  const res = await fetch(url, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
  if (!res.ok) throw new Error(`Export failed (${res.status})`);
  const blob = await res.blob();
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  link.download = filename;
  link.click();
  URL.revokeObjectURL(link.href);
}
