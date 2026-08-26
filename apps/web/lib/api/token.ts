/**
 * Access-token holder. The JWT access token lives in memory (+ localStorage for
 * reload persistence). The refresh token is an HttpOnly cookie the browser sends
 * automatically — it is never readable here. Role/tenant come from /me, never from
 * this token, and the backend remains the authority for every action.
 */
const STORAGE_KEY = "decisionos-token";
let current: string | null = null;
const listeners = new Set<(t: string | null) => void>();

function load(): string | null {
  if (current !== null) return current;
  if (typeof window === "undefined") return null;
  try {
    current = window.localStorage.getItem(STORAGE_KEY);
  } catch {
    current = null;
  }
  return current;
}

export function getToken(): string | null {
  return load();
}

export function setToken(token: string | null): void {
  current = token;
  if (typeof window !== "undefined") {
    try {
      if (token) window.localStorage.setItem(STORAGE_KEY, token);
      else window.localStorage.removeItem(STORAGE_KEY);
    } catch {
      /* storage unavailable — memory-only session */
    }
  }
  listeners.forEach((cb) => cb(token));
}

export function subscribeToken(cb: (t: string | null) => void): () => void {
  listeners.add(cb);
  return () => listeners.delete(cb);
}
