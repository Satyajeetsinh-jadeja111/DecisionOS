import { apiFetch } from "./client";
import { setToken } from "./token";
import type { Me, TokenResponse } from "./types";

export interface SignupPayload {
  email: string;
  password: string;
  name: string;
  org_name?: string;
}
export interface LoginPayload {
  email: string;
  password: string;
}

export const auth = {
  async signup(payload: SignupPayload): Promise<TokenResponse> {
    const res = await apiFetch<TokenResponse>("/auth/signup", {
      method: "POST",
      body: payload,
      anonymous: true,
    });
    setToken(res.access_token);
    return res;
  },
  async login(payload: LoginPayload): Promise<TokenResponse> {
    const res = await apiFetch<TokenResponse>("/auth/login", {
      method: "POST",
      body: payload,
      anonymous: true,
    });
    setToken(res.access_token);
    return res;
  },
  async logout(): Promise<void> {
    const csrf = document.cookie.match(/(?:^|; )decisionos_csrf=([^;]*)/)?.[1];
    try {
      await apiFetch<void>("/auth/logout", {
        method: "POST",
        headers: csrf ? { "X-CSRF-Token": decodeURIComponent(csrf) } : {},
        noRetry: true,
      });
    } finally {
      setToken(null);
    }
  },
  me(signal?: AbortSignal): Promise<Me> {
    return apiFetch<Me>("/me", { signal });
  },
  oauthUrl(provider: string): string {
    return `${process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001/v1"}/auth/oauth/${provider}`;
  },
};
