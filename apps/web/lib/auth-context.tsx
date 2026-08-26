"use client";

import { createContext, useCallback, useContext, useEffect, useState } from "react";
import type { ReactNode } from "react";

import { api, getToken, setToken, subscribeToken } from "./api";
import type { Me, Role } from "./api";

interface AuthState {
  me: Me | null;
  role: Role | null;
  loading: boolean;
  authenticated: boolean;
  reload: () => Promise<void>;
  signOut: () => Promise<void>;
  setSession: (me: Me) => void;
}

const AuthContext = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: ReactNode }): JSX.Element {
  const [me, setMe] = useState<Me | null>(null);
  const [loading, setLoading] = useState(true);

  const reload = useCallback(async () => {
    if (!getToken()) {
      setMe(null);
      setLoading(false);
      return;
    }
    try {
      const data = await api.auth.me();
      setMe(data);
    } catch {
      setMe(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void reload();
    // Re-sync if the token changes in another tab / after refresh failure.
    return subscribeToken((t) => {
      if (!t) setMe(null);
    });
  }, [reload]);

  const signOut = useCallback(async () => {
    try {
      await api.auth.logout();
    } finally {
      setToken(null);
      setMe(null);
    }
  }, []);

  const setSession = useCallback((data: Me) => setMe(data), []);

  return (
    <AuthContext.Provider
      value={{
        me,
        role: me?.role ?? null,
        loading,
        authenticated: me !== null,
        reload,
        signOut,
        setSession,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

// The pre-auth state used when no provider is present — i.e. during server-side
// static prerendering, where the server cannot know the viewer's session. Returning
// this (instead of throwing) lets Next prerender the logged-out/loading shell of any
// page without crashing the build ("useAuth must be used within <AuthProvider>"),
// which surfaced only under containerized `next build`. In the browser the provider
// is always present, so this fallback never applies at runtime and behavior is
// unchanged; hydration replaces the prerendered shell with the real session.
const SSR_FALLBACK: AuthState = {
  me: null,
  role: null,
  loading: true,
  authenticated: false,
  reload: async () => {},
  signOut: async () => {},
  setSession: () => {},
};

export function useAuth(): AuthState {
  const ctx = useContext(AuthContext);
  return ctx ?? SSR_FALLBACK;
}

/** UI-only capability check. The backend remains the authority for every action. */
export function canWrite(role: Role | null): boolean {
  return role === "owner" || role === "member";
}
