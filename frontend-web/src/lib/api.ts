export const WEB_ACCESS_KEY = "sms_web_access_token";
export const WEB_REFRESH_KEY = "sms_web_refresh_token";

export function getWebToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(WEB_ACCESS_KEY);
}

export function setWebTokens(access: string, refresh?: string) {
  if (typeof window === "undefined") return;
  localStorage.setItem(WEB_ACCESS_KEY, access);
  if (refresh) localStorage.setItem(WEB_REFRESH_KEY, refresh);
}

export function clearWebTokens() {
  if (typeof window === "undefined") return;
  localStorage.removeItem(WEB_ACCESS_KEY);
  localStorage.removeItem(WEB_REFRESH_KEY);
}

export async function webFetch<T = unknown>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getWebToken();
  const headers = new Headers(options.headers || {});
  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  if (options.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  const res = await fetch(path, { ...options, headers });
  if (!res.ok) {
    let msg = `Request failed (${res.status})`;
    try {
      const err = await res.json();
      msg = err?.error?.message || err?.detail || msg;
    } catch {
      // ignore
    }
    throw new Error(msg);
  }
  return (await res.json()) as T;
}

export async function webDownload(path: string, filename: string) {
  const token = getWebToken();
  const headers: Record<string, string> = {};
  if (token) headers["Authorization"] = `Bearer ${token}`;
  const res = await fetch(path, { headers });
  if (!res.ok) throw new Error(`Download failed (${res.status})`);
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}
