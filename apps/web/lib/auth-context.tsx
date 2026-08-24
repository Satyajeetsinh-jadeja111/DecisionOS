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

export function useAuth(): AuthState {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within <AuthProvider>");
  return ctx;
}

/** UI-only capability check. The backend remains the authority for every action. */
export function canWrite(role: Role | null): boolean {
  return role === "owner" || role === "member";
}
