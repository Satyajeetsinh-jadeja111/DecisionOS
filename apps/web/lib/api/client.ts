import { getToken, setToken } from "./token";
import type { TokenResponse } from "./types";

export const API_BASE =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") ?? "http://localhost:8001/v1";

export interface Problem {
  type?: string;
  title?: string;
  status?: number;
  detail?: string;
  errors?: Array<{ loc: unknown[]; msg: string; type: string }>;
  retry_after?: number;
}

/** Normalized API error. Never leaks stack traces to the UI. */
export class ApiError extends Error {
  readonly status: number;
  readonly problem: Problem;
  readonly retryAfter?: number;
  constructor(status: number, problem: Problem) {
    super(problem.detail || problem.title || `Request failed (${status})`);
    this.name = "ApiError";
    this.status = status;
    this.problem = problem;
    this.retryAfter = problem.retry_after;
  }
  get isAuth(): boolean {
    return this.status === 401;
  }
  get isForbidden(): boolean {
    return this.status === 403;
  }
  get isNotFound(): boolean {
    return this.status === 404;
  }
  get isRateLimited(): boolean {
    return this.status === 429;
  }
  /** First field-level validation message, if any (422). */
  get fieldMessage(): string | null {
    const first = this.problem.errors?.[0];
    return first ? first.msg : null;
  }
}

function readCookie(name: string): string | null {
  if (typeof document === "undefined") return null;
  const m = document.cookie.match(new RegExp("(?:^|; )" + name + "=([^;]*)"));
  return m ? decodeURIComponent(m[1]!) : null;
}

export interface RequestOptions {
  method?: "GET" | "POST" | "PATCH" | "DELETE";
  body?: unknown;
  signal?: AbortSignal;
  headers?: Record<string, string>;
  /** Skip attaching the bearer token (public endpoints). */
  anonymous?: boolean;
  /** Skip the automatic 401 -> refresh -> retry. */
  noRetry?: boolean;
}

let refreshInFlight: Promise<boolean> | null = null;

/** Single-flight refresh using the HttpOnly refresh cookie + CSRF double-submit. */
async function tryRefresh(): Promise<boolean> {
  if (!refreshInFlight) {
    refreshInFlight = (async () => {
      try {
        const csrf = readCookie("decisionos_csrf");
        const res = await fetch(`${API_BASE}/auth/refresh`, {
          method: "POST",
          credentials: "include",
          headers: csrf ? { "X-CSRF-Token": csrf } : {},
        });
        if (!res.ok) return false;
        const data = (await res.json()) as TokenResponse;
        setToken(data.access_token);
        return true;
      } catch {
        return false;
      } finally {
        refreshInFlight = null;
      }
    })();
  }
  return refreshInFlight;
}

async function raw<T>(path: string, opts: RequestOptions, retried: boolean): Promise<T> {
  const headers: Record<string, string> = { ...(opts.headers ?? {}) };
  const token = opts.anonymous ? null : getToken();
  if (token) headers.Authorization = `Bearer ${token}`;
  let payload: BodyInit | undefined;
  if (opts.body !== undefined) {
    headers["Content-Type"] = "application/json";
    payload = JSON.stringify(opts.body);
  }

  let res: Response;
  try {
    res = await fetch(`${API_BASE}${path}`, {
      method: opts.method ?? "GET",
      headers,
      body: payload,
      credentials: "include",
      signal: opts.signal,
    });
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") throw err;
    throw new ApiError(0, { title: "Network error", detail: "Could not reach the DecisionOS API." });
  }

  if (res.status === 401 && !opts.noRetry && !retried && !opts.anonymous) {
    const ok = await tryRefresh();
    if (ok) return raw<T>(path, opts, true);
    setToken(null);
  }

  if (res.status === 204) return undefined as T;

  const text = await res.text();
  const data = text ? (JSON.parse(text) as unknown) : null;

  if (!res.ok) {
    const problem = (data as Problem) ?? {};
    const retryAfter = res.headers.get("Retry-After");
    if (retryAfter) problem.retry_after = Number(retryAfter);
    throw new ApiError(res.status, problem);
  }
  return data as T;
}

export function apiFetch<T>(path: string, opts: RequestOptions = {}): Promise<T> {
  return raw<T>(path, opts, false);
}
